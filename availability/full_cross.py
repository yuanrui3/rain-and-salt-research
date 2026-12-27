"""Complete phase-by-grid enumeration for paired, equal-night scores."""
import math
import numpy as np

EPS = 1e-10


def sign(x):
    return int(x > EPS)-int(x < -EPS)


def summarize(x):
    if np.ma.isMaskedArray(x) or x.shape != (512,4,4) or not np.isfinite(x).all():
        raise ValueError('Incomplete comparison')
    i = np.arange(len(x))
    k = i % 4
    a = x[i,k,k]
    d = x.diagonal(axis1=1,axis2=2).mean(1)
    p = x.mean(1)[i,k]
    g = x.mean(2)[i,k]
    f = x.mean((1,2))
    z = np.stack([a,d,p,g,f,d-a,f-d,p-a,g-a,f-p-g+a])
    means = z.mean(1)
    for t in (z,means):
        for total in (t[5]+t[6],t[7]+t[8]+t[9]):
            np.testing.assert_allclose(total,t[4]-t[0],atol=EPS,rtol=0)
    cells = [math.fsum(x[:,u,v])/512 for u in range(4) for v in range(4)]
    for result,expected in [(means[4],math.fsum(cells)/16),(means[1],math.fsum(cells[::5])/4)]:
        assert abs(result-expected) <= EPS
    signs = [sign(value) for value in f-a]
    return means,tuple(signs.count(j) for j in (-1,0,1)),(min(cells),max(cells))
