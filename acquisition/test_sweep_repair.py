"""Independent constraint projection and direct contrasts after a single loss."""
from contextlib import redirect_stdout
from functools import lru_cache
from io import StringIO
from pathlib import Path
import numpy as np
import sweep_repair as q


@lru_cache(None)
def project(d):
    weights = np.zeros((4,4,4))
    for drop in range(4):
        active = [r for r in range(4) if r!=drop]
        for lamp in range(4):
            t = np.array([(-3,-1,1,3)[d[r][lamp]] for r in active],float)
            v = t-t.mean()
            z = np.ones(3)/3-v*t.mean()/(v@v)
            null = np.cross(t,np.ones(3))
            assert null@null>0 and abs(z@null)<1e-14
            assert min(z)>=0 and abs(z.sum()-1)<1e-14 and abs(z@t)<1e-14
            weights[drop,active,lamp] = z
    return weights


def check(data,d,w,a,c,r):
    weights = project(d)
    np.testing.assert_allclose(weights,w,atol=1e-14,rtol=0)
    slots = np.zeros((4,4,4,16))
    for sweep,order in enumerate(d):
        for time in range(4):
            lamp = order.index(time)
            slots[:,sweep,lamp] = data[:,time+1,lamp]
    target = data[2,0]-data[3,0]-data[0,0]+data[1,0]
    def error(z):
        return np.linalg.norm(z[2]-z[3]-z[0]+z[1]-target)/8
    for drop in range(4):
        left = np.delete(slots,drop,axis=1).mean(axis=1)
        assert abs(c[drop]-error(left))<1e-13
        for branch in range(4):
            mix = slots.mean(axis=1)
            mix[branch] = left[branch]
            assert abs(a[branch,drop]-error(mix))<1e-13
            mix[branch] = (slots[branch]*weights[drop,:,:,None]).sum(axis=0)
            assert abs(r[branch,drop]-error(mix))<1e-13


def affine():
    rng = np.random.default_rng(650)
    base,slope = rng.normal(size=(2,4,1,4,16))
    values = base+slope*np.array([0,-3,-1,1,3])[None,:,None,None]
    for _,d in q.designs():
        assert np.max(q.repair(values,d,q.weights(d)))<1e-13


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    affine()
    out = StringIO()
    with redirect_stdout(out):
        q.report(check)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('SweepRepair.md').read_text()
