"""Round and measure one site's directions. No model or asset inputs here."""
from fractions import Fraction as F
from decimal import Decimal, localcontext, ROUND_HALF_UP
from math import floor
import numpy as np


def quantize(x,mode):
    x = float(x)
    if not -1<=x<=1 or mode not in ('A','B'):
        raise ValueError('Expected a unit component and a known mode')
    t = F(x)
    if mode=='A':
        k = floor(255*(t+1)/2+F(1,2))
    else:
        k = (-1 if t<0 else 1)*floor(abs(t)*127+F(1,2))
    with localcontext() as ctx:
        ctx.prec = 1200
        d = Decimal.from_float(x)
        v = (d+1)*255/2 if mode=='A' else d*127
        assert k == int(v.to_integral_value(rounding=ROUND_HALF_UP))
    return k


def unit(x):
    lengths = np.linalg.norm(x,axis=-1,keepdims=True)
    if not np.isfinite(lengths).all() or (lengths==0).any():
        raise ValueError('Invalid direction')
    return x/lengths


def angles(a,b):
    return np.arctan2(np.linalg.norm(np.cross(a,b),axis=-1),(a*b).sum(axis=-1))


def chord(a,b):
    return 2*np.arcsin(np.minimum(1,np.linalg.norm(unit(a)-unit(b),axis=-1)/2))


def measure(directions,mode):
    raw = np.asarray(directions,dtype=float)
    if raw.ndim!=2 or raw.shape[1]!=3 or not len(raw):
        raise ValueError('Expected nonempty triples')
    unit(raw)  # Validate before packing, even when A would map zero to a nonzero vector.
    codes = [tuple(quantize(x,mode) for x in row) for row in raw]
    q = np.asarray(codes,dtype=int)
    decoded = unit((2*q-255)/255 if mode=='A' else q/127)
    errors = angles(raw,decoded)
    groups = {}
    for i,k in enumerate(codes):
        groups.setdefault(k,[]).append(i)
    count = 0
    hidden = 0.
    membership = np.zeros((len(raw),len(raw)),dtype=bool)
    for group in groups.values():
        count += len(group)*(len(group)-1)//2
        membership[np.ix_(group,group)] = True
        if len(group)>1:
            a = raw[group]
            hidden = max(hidden,float(angles(a[:,None],a[None,:]).max()))
    i,j = np.triu_indices(len(raw),1)
    same = (q[i]==q[j]).all(axis=1)
    assert np.array_equal(same,membership[i,j]) and count==same.sum()
    other = chord(raw[i[same]],raw[j[same]]).max(initial=0.)
    assert abs(hidden-other)<=1e-11
    np.testing.assert_allclose(errors,chord(raw,decoded),atol=1e-11,rtol=0)
    return len(groups),count,float(errors.max()),hidden,float(errors[0])
