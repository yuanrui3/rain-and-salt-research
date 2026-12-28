"""Verify the filter order by explicit site lists and scalar arithmetic."""
from fractions import Fraction as F
from functools import lru_cache
from math import copysign,fsum,hypot,sqrt
from itertools import product
import numpy as np
from drift_order_filter import HERE,sha256,PLAN,blocks,lift,predictions,variants
from test_drift_order_folds import rounded

assert __debug__ and sha256((HERE/'DriftOrderFilterPlan.md').read_bytes()).hexdigest()==PLAN


def indices(h):
    return [[4*(i+u)+j+v for u in range(h) for v in range(h)]
            for i in range(0,4,h) for j in range(0,4,h)]


@lru_cache(None)
def signed(x,g,m):
    v = F(abs(x))*8
    if g=='linear':
        u = round(v*m)
    else:
        u = round(sqrt(float(v))*m)
        for side in [-1,1]:
            edge = F(2*u+side,2*m)
            delta = side*(edge*abs(edge)-v)
            assert delta>0 or (delta==0 and u%2==0)
    return -u if x<0 else u


@lru_cache(None)
def coord(total,den,g):
    v = F(total,den)
    return rounded((v if g=='linear' else v*abs(v))/8,'f')


@lru_cache(None)
def reconstruct(a,b,den,g):
    x,y = coord(a,den,g),coord(b,den,g)
    t = rounded(rounded(x*x,'f')+rounded(y*y,'f'),'f')
    return tuple(map(float,(x,y,rounded(rounded(1-t,'f'),'f',True))))


def mean_unit(values,groups):
    xyz = np.stack([sum(values[...,i,:] for i in group) for group in groups],axis=-2)
    length = np.hypot(np.hypot(xyz[...,0],xyz[...,1]),xyz[...,2])
    return xyz/length[...,None]


def independent(x,g,b,p,groups):
    if not b:
        def scalar(q):
            return q if g=='linear' else copysign(sqrt(8*abs(q)),q)
        def apply(values):
            t = fsum(map(scalar,values))/len(values)
            return t if g=='linear' else t*abs(t)/8
        cells,idx = np.unique(x.reshape(-1,48),axis=0,return_inverse=True)
        out = []
        for row in cells:
            local = []
            for group in groups:
                a,c = [apply([row[3*i+j] for i in group]) for j in [0,1]]
                local.append([a,c,sqrt(1-a*a-c*c)])
            out.append(local)
        return np.array(out)[idx.ravel()].reshape(*x.shape[:3],len(groups),3)
    m = 2**(b-1)-1
    uq,inv = np.unique(x[...,:2],return_inverse=True)
    codes = np.array([signed(float(v),g,m) for v in uq])[inv.ravel()].reshape(x[...,:2].shape)
    if p=='codes':
        codes = np.stack([sum(codes[...,i,:] for i in group) for group in groups],axis=-2)
        m *= len(groups[0])
    uq,inv = np.unique(codes.reshape(-1,2),axis=0,return_inverse=True)
    rows = [reconstruct(int(a),int(c),m,g) for a,c in uq]
    v = np.array(rows)[inv.ravel()].reshape(*codes.shape[:-1],3)
    return v if p=='codes' else mean_unit(v,groups)


def metrics(x):
    v = (x[:,:,2]-x[:,:,0])-(x[:,:,3]-x[:,:,1])
    e = np.einsum('ijkl,ijkl->ij',v,v)/v.shape[2]
    a,c = np.sqrt(e.mean(axis=1))
    return ('L' if a-c>1e-9 else 'H' if c-a>1e-9 else 'T'),np.sqrt(e)
