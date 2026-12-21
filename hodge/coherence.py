"""Partition signed lighting error by site and BC5 block membership."""
from math import sqrt
from functools import lru_cache
import numpy as np


@lru_cache(maxsize=2)
def weights(width):
    if width not in (0,5):
        raise ValueError('width')
    def axis(n):
        t = width/80
        return sum(w*np.eye(n-2,n,k=k) for k,w in enumerate((t,1-2*t,t)))
    w = np.kron(axis(17),axis(13))
    assert np.all(w.sum(1)==1) and np.all(np.count_nonzero(w,1)==(9 if width else 1))
    w.flags.writeable = False
    return w


def membership(origin):
    x,y = origin
    if x not in range(4) or y not in range(4):
        raise ValueError('offset')
    i,j = np.divmod(np.arange(221),13)
    return (i+x)//4+5*((j+y)//4)


def moments(a,groups):
    if (a.shape!=(len(groups),len(groups)) or not np.isfinite(a).all()
            or not np.allclose(a,a.T,atol=1e-18,rtol=1e-12)):
        raise ValueError('finite symmetric form required')
    _,g = np.unique(groups,return_inverse=True)
    n = g.max()+1
    matrix = np.bincount((n*g[:,None]+g).ravel(),weights=a.ravel(),
                         minlength=n*n).reshape(n,n)
    return np.trace(matrix),2*sqrt(np.square(np.triu(matrix,1)).sum())


def components(a,blocks):
    d,site_sd = moments(a,np.arange(len(a)))
    kept,block_sd = moments(a,blocks)
    equal = blocks[:,None]==blocks
    b = a[equal & ~np.eye(len(a),dtype=bool)].sum()
    c = a[~equal].sum()
    total = a.sum()
    np.testing.assert_allclose([d+b,d+b+c],[kept,total],atol=1e-16,rtol=1e-10)
    return d,b,c,kept,total,site_sd,block_sd


def decompose(linear,chart,origin,width):
    if linear.shape!=chart.shape or linear.ndim!=2 or len(linear)!=221 or not linear.shape[1]:
        raise ValueError('expected matching site by lamp arrays')
    w = weights(width)
    a = (w.T@w)*(linear@linear.T-chart@chart.T)/(len(w)*linear.shape[1])
    return components(a,membership(origin))


def decision(value):
    if not np.isfinite(value):
        raise ValueError('nonfinite contrast')
    return 'tie' if abs(value)<=1e-16 else 'win' if value<0 else 'loss'
