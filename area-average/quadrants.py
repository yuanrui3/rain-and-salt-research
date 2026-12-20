"""Quadrant integration on the two original branches, without polynomial weights."""
from fractions import Fraction as F
from itertools import product
from math import ldexp
import numpy as np

UNIT = 2**160


def integer(v):
    def convert(x):
        z = ldexp(float(x),160)
        assert z.is_integer()
        return int(z)
    return np.array([convert(x) for x in v.flat],dtype=object).reshape(v.shape)


def sample(v,i,j):
    # Displacements in sixteenths, scaled by 16**2.
    assert abs(i)<=8 and abs(j)<=8
    x,y = (1 if i>=0 else -1), (1 if j>=0 else -1)
    u,w = abs(i),abs(j)
    def crop(a,b):
        return v[:,1+a:16+a,1+b:12+b]
    return ((16-u)*((16-w)*crop(0,0)+w*crop(0,y))
            +u*((16-w)*crop(x,0)+w*crop(x,y)))


def change(v):
    return v[1]-v[0]


def score(fields,n):
    assert n in range(5)
    names = ('neural','table','omitted')
    point = {k:change(sample(fields[k],0,0)) for k in names}
    avg = {k:change(sum(sample(v,i,j) for i,j in product((-n,n),repeat=2)))
           for k,v in fields.items()}
    def loss(v):
        return int((v*v).sum())
    # Integrate each squared error, including the full target square, before
    # differencing. Composite Simpson integrates the piecewise biquadratic.
    totals = dict.fromkeys(names,0)
    nodes = list(zip((-2*n,-n,0,n,2*n),(1,4,2,4,1)))
    for (i,u),(j,w) in product(nodes,repeat=2):
        target = change(sample(fields['target'],i,j))
        for k in names:
            totals[k] += u*w*loss(point[k]-target)
    unit = 165*(256*UNIT)**2
    return {k:(F(loss(avg[k]-avg['target']),16*unit),
               F(loss(4*point[k]-avg['target']),16*unit),
               F(totals[k],144*unit)) for k in names}
