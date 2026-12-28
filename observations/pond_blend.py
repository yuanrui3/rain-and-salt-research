"""Two shading evaluations with the original unrounded frost."""
from pathlib import Path
import numpy as np
from preview_light import setup,TIMES,solver,block,surface,close,rms,read,EPS


def light(f,g):
    mat = surface.material(f,g,'neural')
    x,y,z,r = np.moveaxis(mat,-1,0)
    side = np.stack([x,-x,y,-y],axis=-1)
    beam = (3*side+4*z[...,None])/5
    half = (side+3*z[...,None])/np.sqrt(10.)
    assert min(beam.min(),half.min())>0
    return beam*(.3+.5*half**(2/r[...,None]**2-2))


def signed(v):
    return (v[2]-v[3])-(v[0]-v[1])


def mixture(low,high,u):
    result = signed(low+(high-low)*u[...,None,None])
    # Split the uniform rounding offset at all four thresholds per pair.
    edges = np.sort(np.stack([np.zeros_like(u[0]),*u,np.ones_like(u[0])]),axis=0)
    total = np.zeros_like(low[0])
    for a,b in zip(edges[:-1],edges[1:],strict=True):
        val = np.where((u>a)[...,None,None],high,low)
        total += (b-a)[...,None,None]*signed(val)
    close(result,total)
    return result


def frame(f,g):
    pos = 255*f
    k = np.floor(pos)
    u = pos-k
    assert k.min()>=0 and k.max()<255
    close(((1-u)*k+u*(k+1))/255,f)
    blend = mixture(light(k/255,g),light((k+1)/255,g),u)
    return dict(raw=signed(light(f,g)),byte=signed(light(np.floor(pos+.5)/255,g)),blend=blend)


def main():
    lo = np.arange(4.).reshape(4,1,1,1)
    hi = lo**2
    for v in (0.,1.):
        close(mixture(lo,hi,np.full((4,1),v)),signed(hi if v else lo))
    mixture(lo,hi,np.array([0.,1.,.25,.25]).reshape(4,1))
    outputs,e,gate = setup()
    g = np.stack([gate[::2],gate[1::2]]*2)
    print('method seconds thickness frost closed open')
    frames = []
    for method,label,a,b in outputs:
        if label!='commit' or method=='limit':
            continue
        for t in TIMES:
            states = [solver(0)(v,block(e,t)) for v in (a,b)]
            q = np.stack([v[s::2] for v in states for s in (0,1)])
            x = surface.mm(q)
            f = .85*q[...,1]*surface.smooth(x/1.6)
            dx = abs(x[2:]-x[:2])>1e-12
            df = abs(f[2:]-f[:2])>1e-12
            print(method,t,dx.sum(),df.sum(),(df&(g[:2]==0)).sum(),(df&(g[:2]>0)).sum())
            if method=='learned':
                frames.append(frame(f,g))
    archive = Path(__file__).with_name('preview-light.txt').read_text().splitlines()
    print('mode metric rms pairs')
    target = frames[2]['raw']
    for name in ('raw','byte','blend'):
        fixed,forward,reverse = read(np.stack([frame_[name] for frame_ in frames]))
        avg = (forward+reverse)/2
        for key,x in [('fixed',fixed),('average',avg),('timing',avg-fixed),
                      ('fixed_raw',fixed-target),('average_raw',avg-target)]:
            print(name,key,f'{rms(x):.12f}',np.any(abs(x)>EPS,axis=(1,2)).sum())
        if name!='blend':
            for key,x in [('fixed',fixed),('average',avg)]:
                row, = [r.split() for r in archive if r.startswith(f'learned commit {name} {key} ')]
                close(rms(x),float(row[4]))
                close(rms(x-fixed),float(row[5]))


if __name__=='__main__':
    main()
