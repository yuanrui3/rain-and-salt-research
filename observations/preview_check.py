"""Scalar continuation and a lamp-first reconstruction of the preview table."""
from math import exp,log1p,sqrt
from pathlib import Path
import numpy as np
from study import pond,surface,policy,order_change,physical
from cell import rates


def toy():
    # Heat is negative in ice. The toy update acts on positive thickness.
    def state(values):
        return np.column_stack((-np.array(values,float),np.zeros(4)))
    z = state([2,1,0,1])
    e = np.zeros((4,11))
    e[:,2] = 1440
    def advance(q,w):
        return state(q[:,0]**2+w[:,2]/480)
    end = []
    for t,ref,mae in [(480,[27,6,3,6],(2,4,3)),(960,[37,10,5,10],(5.5,8,7))]:
        at = np.full(4,t)
        preview,direct = policy(advance,z,e,at,False)
        mid,saved = policy(advance,z,e,at,True)
        np.testing.assert_array_equal(mid,preview)
        np.testing.assert_array_equal(direct,state([7,4,3,4]))
        np.testing.assert_array_equal(saved,state(ref))
        assert physical(saved,state([25,7,8,6]),state([25,6,8,7]))==mae
        end.append(saved)
    assert order_change(*end)==sqrt(20)
    assert np.mean((end[1][:,0]-end[0][:,0])**2)==34
    assert order_change(end[0],end[1][[0,1,3,2]])==sqrt(50)


def continued(z,r,t):
    h,y = z
    a,b,d,k = r
    hours = t/3600
    if h<0:
        width = -(h+a*hours)
        age = hours
    elif a<0:
        age = max(0.,hours-log1p(-h*b/a)/b)
        width = -a*age
        y = 0.
    else:
        return 0.
    if width<=0:
        return 0.
    f = min(1.,width/1.6)
    return .85*(d+(y-d)*exp(-k*age))*f*f*(3-2*f)


def lamps(q,r,gate):
    out = {}
    for t in (15,85,120,155,225):
        raw = np.array([continued(z,p,t) for z,p in zip(q,r,strict=True)])
        for mode,v in [('raw',raw),('byte',np.floor(255*raw+.5)/255)]:
            grid = surface.material(v,gate,'neural')
            x,y,z,rough = np.moveaxis(grid,-1,0)
            for j,side in enumerate([x,-x,y,-y]):
                cosine = (side+3*z)/sqrt(10)
                beam = .6*side+.8*z
                assert np.min(cosine)>0 and np.min(beam)>0
                out[mode,t,j] = beam*(.3+.5*np.exp(2*(1-rough**2)*np.log(cosine)/rough**2))
    return out


def main():
    toy()
    rows = [v.split() for v in Path(__file__).with_name('preview-light.txt').read_text().splitlines()[1:]]
    assert len(rows)==len({tuple(row[:4]) for row in rows})==72
    z,hist = pond.generate('train')
    learned = pond.fit(z,hist)
    for j in range(3):
        z = pond.advance(z,hist[:,j],10)
    keep = (hist[:,3,2]>=1440)&(hist[:,3,2]<3600)
    z,e = z[keep],hist[keep,3]
    assert len(z)==328
    ref = pond.advance(z,e,10)
    gate = surface.smooth((surface.packed(ref)[:,0]/255-.04)/.90)
    assert (gate>0).sum()==185
    coeff = np.stack(rates(e),axis=1)
    fw = (15,85,155,225)
    rv = fw[::-1]
    fixed = (120,)*4
    clocks = dict(fixed=(fixed,fixed),forward=(fw,fw),reverse=(rv,rv),FR=(fw,rv),RF=(rv,fw))
    checked = 0
    for method,update in [('limit',lambda x,y:pond.advance(x,y,0)),
                          ('coarse',lambda x,y:pond.advance(x,y,3600)),('learned',learned)]:
        short,long = e.copy(),e.copy()
        short[:,2] = 480
        long[:,2] -= 480
        direct = update(z,e)
        early,late = update(update(z,short),long),update(update(z,long),short)
        for policy_name,(a,b) in [('read',(direct,direct)),('commit',(early,late))]:
            left = lamps(a,coeff,gate)
            right = lamps(b,coeff,gate)
            for mode in ('raw','byte'):
                signals = {}
                for name,(c,d) in clocks.items():
                    gap = np.stack([right[mode,d[j],j]-left[mode,c[j],j] for j in range(4)])
                    signals[name] = gap[:,::2]-gap[:,1::2]
                signals['average'] = (signals['forward']+signals['reverse'])*.5
                for name,x in signals.items():
                    row, = [v for v in rows if v[:4]==[method,policy_name,mode,name]]
                    for value,target in zip((x,x-signals['fixed']),row[4:6],strict=True):
                        assert abs(np.linalg.norm(value.ravel())/sqrt(value.size)-float(target))<1e-10
                    assert np.any(abs(x)>1e-10,axis=(0,2)).sum()==int(row[-1])
                    checked += 1
    assert checked==72
    print('PASS preview fixture, pair reversal, scalar continuation and 72 lamp-first checks')


if __name__=='__main__':
    main()
