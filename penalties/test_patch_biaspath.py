"""Independent scalar bases and weighted triple sums."""
from collections import Counter
from math import floor
from pathlib import Path
import numpy as np
from test_patch_normal import scalar,load_model
from test_patch_taper import replay


def basis(model,mode):
    raw = np.concatenate([scalar(model,mode,p)[:55] for p in (100,0,142,251)],axis=1)
    xy = .14*raw[:,:,:2]
    z = np.concatenate((xy,np.ones((55,64,1))),axis=2)
    z = z/np.sqrt((z*z).sum(axis=2,keepdims=True))
    r = .09+.42*np.arange(55)[:,None]/255+.16*raw[:,:,2]
    return np.trunc(255*r+.5).astype(int),np.trunc(127.5*(1+z)+.5).astype(int).reshape(55,-1)


def audit(triples,a,n):
    g = np.zeros((3,3),dtype=np.int64)
    counts = [0]*5
    total = 0
    for (h,t,x),num in triples.items():
        steps = np.diff(np.stack([a[h],a[t],a[x],n[x]]),axis=0)
        g += num*(steps@steps.T)
        def error(k,j):
            d = n[k]-a[j]
            return int(d@d)
        total += num*error(x,h)
        better = error(x,h)<error(t,h)
        counts[0 if better else 1 if error(x,h)==error(t,h) else 2] += num
        counts[3] += num*(x!=t)
        counts[4] += num*(better and error(x,t)>error(t,t))
    assert g.sum()==total
    size = 4160*a.shape[1]
    return [*np.sqrt(np.r_[g.diagonal(),total]/size),*(2*g[np.triu_indices(3,1)]/size),*counts]


def check():
    rows = iter(Path(__file__).with_name('patch-biaspath.txt').read_text().splitlines())
    model = load_model()
    ref,net = (basis(model,m) for m in ('reference','neural'))
    for w in (.001,.005,.02):
        source = replay(w,60)
        for method in ('intended','product','limit'):
            triples = Counter()
            for (i,j),val in np.ndenumerate(source[:,:,0]):
                hard = source[i,j,1]
                x = {'intended':val,'product':source[i,j,3],
                     'limit':hard if 2*(i-j)-1>=3200*w else 0.}[method]
                triples[tuple(floor(u+.5) for u in (hard,val,x))] += 1
            for k,label in enumerate(('rough','normal')):
                fields = next(rows).split()
                assert fields[:3]==[str(w),method,label]
                result = audit(triples,ref[k],net[k])
                assert method!='intended' or result[1]==0
                np.testing.assert_allclose(list(map(float,fields[3:])),result,rtol=0,atol=1e-9)
    assert not list(rows)


if __name__=='__main__':
    check()
