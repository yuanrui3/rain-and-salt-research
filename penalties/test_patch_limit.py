"""Direct calls in chronological order, including the last in-band minimum."""
from pathlib import Path
import numpy as np
from patch_limit import product
from test_patch_taper import amplitude


def brute(i,j,w,n):
    x,v = (3136+2*i)/3200,(3137+2*j)/3200
    value = amplitude(v)
    for start,step in ((x,-v/n),(x-v,2/n)):
        for t in range(n):
            u = (start+step*(t+int(step<0)))/w
            if u<=0:
                return 0.
            if u<1:
                value *= 3*u*u-2*u**3
    return value


def check():
    archive = iter(Path(__file__).with_name('patch-limit.txt').read_text().splitlines())
    for w in (.001,.005,.02):
        q = (3137+2*np.arange(64))/3200
        a = np.array(list(map(amplitude,q)))
        b = (3136+2*np.arange(65)[:,None])/3200-q
        t = np.clip(b/w,0,1)
        correct = a*(3*t**2-2*t**3)
        limit = a*(b>=w)
        start = prev = product(w,60)
        for p in range(15):
            n = 60*2**p
            z = product(w,n)
            if n in (60,240):
                direct = [[brute(i,j,w,n) for j in range(64)] for i in range(65)]
                np.testing.assert_allclose(direct,z,rtol=0,atol=1e-9)
            if p==14:
                k = max(i for i in range(1,65) if (2*i-1)<3200*w)
                np.testing.assert_allclose(brute(k,0,w,n),z[k,0],rtol=0,atol=1e-9)
            def gap(other):
                return abs(np.trunc(.5+z)-np.trunc(.5+other))
            r,s = gap(correct),gap(limit)
            row = [w,n,(gap(prev)>0).sum(),gap(start).max(),(r>0).sum(),r.max(),
                   (s>0).sum(),s.max(),abs(z-limit).max()]
            np.testing.assert_allclose(list(map(float,next(archive).split())),row,rtol=0,atol=1e-9)
            prev = z
    assert not list(archive)


if __name__=='__main__':
    check()
