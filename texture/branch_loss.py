"""Endpoint and signed interaction losses for four registered branches."""
from itertools import combinations
import numpy as np

SIGNS = (-1,1,1,-1)


def effect(x):
    return (x[...,1,:]-x[...,0,:])-(x[...,3,:]-x[...,2,:])


def decompose(predicted,truth):
    p,y = (np.asarray(a,dtype=float) for a in (predicted,truth))
    if (p.shape!=y.shape or p.ndim<3 or p.shape[-2]!=4 or p.shape[-1] not in (1,3)
            or not p.size or not np.isfinite(p).all() or not np.isfinite(y).all()):
        raise ValueError('expected matched groups of four scalar or vector endpoints')
    e = p-y
    endpoint = np.mean(np.sum(e*e,axis=-1),axis=-1)
    interaction = np.sum((effect(p)-effect(y))**2,axis=-1)
    cross = sum(2*SIGNS[i]*SIGNS[j]*(e[...,i,:]*e[...,j,:]).sum(-1)
                for i,j in combinations(range(4),2))
    np.testing.assert_allclose(interaction,4*endpoint+cross,atol=1e-12,rtol=0)
    assert np.all(interaction>=0) and np.all(interaction<=16*endpoint+1e-12)
    return np.array([endpoint.mean(),interaction.mean(),cross.mean()])


def reversal(candidate,control):
    a,b = (np.asarray(x,dtype=float) for x in (candidate,control))
    if a.shape!=(8,3) or b.shape!=a.shape or not np.isfinite([a,b]).all():
        raise ValueError('expected eight paired phase summaries')
    d = a-b
    np.testing.assert_allclose(d[:,1],4*d[:,0]+d[:,2],atol=1e-12,rtol=0)
    count = int(((d[:,0]>1e-12)&(d[:,1]<-1e-12)).sum())
    pooled = d.mean(0)
    return count,bool(count>=7 and pooled[0]>1e-12 and pooled[1]<-1e-12)
