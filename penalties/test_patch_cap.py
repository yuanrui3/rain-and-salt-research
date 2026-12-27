"""Independent depth search from scalar trajectories at 20 mm."""
from pathlib import Path
from math import ceil
import numpy as np
from test_patch_normal import scalar,path
from patch_cap import fixture,load_model


def fields(events,r,step):
    z = np.array([list(path((-20.,r),e,step!=0)) for e in events]).transpose(1,0,2)
    loss = z[:,:,0]+20
    assert loss.max()<18
    def at(mm):
        x = mm/1000-loss
        def s(v):
            t = np.clip(v,0,1)
            return 3*t*t-2*t**3
        raw = np.stack([255*s(x/1.25),216.75*z[:,:,1]*s(x/1.6)],axis=2)
        q = np.trunc(.5+raw).astype(int)
        return q,abs(raw-q),x
    return at,loss


def pixels(basis,f):
    v = basis[f]
    x,y = .14*v[:,:,0],.14*v[:,:,1]
    n = np.stack((x,y,np.ones_like(x)),axis=2)/np.sqrt(1+x*x+y*y)[:,:,None]
    rough = .09+.42*f[:,None]/255+.16*v[:,:,2]
    return np.trunc(.5+255*rough),np.trunc(.5+127.5*(n+1))


def check():
    model = load_model()
    bases = [np.concatenate([scalar(model,m,p) for p in (100,0,142,251)],axis=1)
             for m in ('neural','reference')]
    _,_,weather = fixture(model)
    rows = iter(Path(__file__).with_name('patch-cap.txt').read_text().splitlines())
    for name in ('thaw','cold'):
        for step in (0,10):
            for r in (0.,.5,1.):
                at,loss = fields(weather[name],r,step)
                safe = ceil(1600+max(0,loss.max()*1000))
                ref,error,_ = at(20000)
                for t in (0,1):
                    lo,hi = 1599,safe
                    while hi-lo>1:
                        mid = (lo+hi)//2
                        if abs(at(mid)[0]-ref).max()<=t:
                            hi = mid
                        else:
                            lo = mid
                    q,frac,x = at(hi)
                    assert x.min()>0 and (q[:,:,0]==255).all()
                    gap = abs(q-ref)
                    assert gap.max()<=t
                    values = [safe,hi,*gap.max(axis=(0,1))]
                    pairs = np.unique(np.stack((q[:,:,1],ref[:,:,1]),axis=2).reshape(-1,2),axis=0)
                    for basis in bases:
                        a,b = [pixels(basis,v) for v in pairs.T]
                        values.extend([abs(i-j).max() for i,j in zip(a,b)])
                    errors = [frac.max(),error.max()]
                    if hi==1600:
                        values.extend([-1]*6)
                    else:
                        prev,prior,x = at(lo)
                        assert x.min()>0
                        errors.append(prior.max())
                        i,j = np.argwhere((abs(prev-ref)>t).any(axis=2))[0]
                        values.extend([i+1,j,*ref[i,j],*prev[i,j]])
                    row = next(rows).split()
                    assert row[:4]==[name,str(step),str(r),str(t)]
                    assert list(map(int,row[4:-1]))==values
                    assert abs(float(row[-1])-(.5-max(errors)))<1e-9
    assert not list(rows)


if __name__=='__main__':
    check()
