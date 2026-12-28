"""Separate a stored preview from sampling the lights at different instants."""
from pathlib import Path
import runpy
import numpy as np
from study import pond,surface,solver,block,PRIMARY,policy,close,contrast,order_change,rms

HERE = Path(__file__).resolve().parent
TIMES = (15,85,120,155,225)
CLOCKS = ((2,2,2,2),(0,1,3,4),(4,3,1,0))
EPS = 1e-10


def setup():
    start,weather = pond.generate('train')
    fit = pond.fit(start,weather)
    starts = pond.rollout(start,weather[:,:3],solver(10))[:,-1]
    mask = np.isin(weather[:,3,2],np.array(PRIMARY)*60)
    np.testing.assert_array_equal(mask[::2],mask[1::2])
    z,e = starts[mask],weather[mask,3]
    np.testing.assert_array_equal(e[::2],e[1::2])
    assert len(z)==328
    ref = solver(10)(z,e)
    gate = surface.smooth((surface.packed(ref)[:,0]/255-.04)/.90)
    archive = (HERE/'results.txt').read_text().splitlines()
    outputs = []
    for name,update in [('limit',solver(0)),('coarse',solver(3600)),('learned',fit)]:
        for commit,label in [(False,'read'),(True,'commit')]:
            a,b = [policy(update,z,e,at,commit)[1]
                   for at in (np.full(len(e),480.),e[:,2]-480)]
            if not commit or name=='limit':
                close(a,b)
            drift = order_change(a,b)
            changed = int((surface.packed(a)[:,2]!=surface.packed(b)[:,2]).sum())
            row, = [s.split() for s in archive if s.startswith(name+' '+label+' ')
                    and s.split()[2] not in ('early','late')]
            assert abs(float(row[3])-drift)<5.01e-11 and int(row[6])==changed
            outputs.append((name,label,a,b))
    return outputs,e,gate


def images(q,e,gate,shade):
    original = q.copy()
    states = []
    prev = q.copy()
    elapsed = 0
    for t in TIMES:
        direct = solver(0)(q.copy(),block(e,t))
        prev = solver(0)(prev,block(e,t-elapsed))
        elapsed = t
        close(direct,prev)
        states.append(direct)
    np.testing.assert_array_equal(q,original)
    z = np.stack(states)
    width = np.clip(surface.mm(z)/1.6,0.,1.)
    frost = .85*z[:,:,1]*width**2*(3-2*width)
    packed = surface.packed(z)[:,:,2]
    np.testing.assert_array_equal(packed,np.floor(255*frost+.5))
    out = {}
    for label,x in [('byte',packed/255.),('raw',frost)]:
        mat = surface.material(x,np.broadcast_to(gate,x.shape),'neural')
        # The acquisition function also checks each lamp by scalar components.
        light = shade(mat)
        assert light.shape==(5,328,16,4)
        out[label] = light[:,::2]-light[:,1::2]
    return out


def read(s):
    return [np.stack([s[t,:,:,j] for j,t in enumerate(clock)],axis=-1) for clock in CLOCKS]


def compare(a,b):
    x,y = read(a),read(b)
    target,fwd,rev = [v-u for u,v in zip(x,y,strict=True)]
    cross,other = y[2]-x[1],y[1]-x[2]
    avg = (cross+other)/2
    close(avg,(fwd+rev)/2)
    i = np.array([0,1,3,4])
    j = np.arange(4)
    delta = b-a
    mean = (delta[i,:,:,j]+delta[i[::-1],:,:,j])/2
    total = a+b
    flip = (total[i[::-1],:,:,j]-total[i,:,:,j])/2
    close(avg,np.moveaxis(mean,0,-1))
    close(cross,np.moveaxis(mean+flip,0,-1))
    close(other,np.moveaxis(mean-flip,0,-1))
    return target,fwd,rev,cross,other,avg


def main():
    outputs,e,gate = setup()
    shade = runpy.run_path(str(HERE.parent/'acquisition/study.py'))['shade']
    print('solver policy frost clock rms error active_pairs')
    for model,label,a,b in outputs:
        left = images(a,e,gate,shade)
        right = left if np.array_equal(a,b) else images(b,e,gate,shade)
        for mode in ('byte','raw'):
            rows = compare(left[mode],right[mode])
            for name,v in zip(('fixed','forward','reverse','FR','RF','average'),rows,strict=True):
                count = np.count_nonzero(np.max(abs(v),axis=(1,2))>EPS)
                if (label=='read' or model=='limit') and name not in ('FR','RF'):
                    assert count==0
                print(model,label,mode,name,f'{rms(v):.12f}',f'{rms(v-rows[0]):.12f}',count)


if __name__=='__main__':
    main()
