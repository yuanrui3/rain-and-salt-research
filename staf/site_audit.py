"""Independent polynomial expansion by homogeneous gradient rows."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement
from math import lcm


def expand(points):
    # Integer homogeneous representatives, clearing each row separately.
    pairs = list(combinations_with_replacement(range(4),2))
    # Permute to match the direct determinant's first six columns.
    order = [(0,0),(1,1),(2,2),(0,1),(0,2),(1,2),(0,3),(1,3),(2,3),(3,3)]
    assert sorted(order)==pairs
    top = []
    factor = 2
    for point in points:
        p = [F(x) for x in point]+[F(1)]
        d = lcm(*(v.denominator for v in p))
        factor *= d*d
        q = [int(v*d) for v in p]
        top.append([q[i]*q[j] for i,j in order])

    @lru_cache(None)
    def minor(columns):
        size = len(columns)
        if not size:
            return 1
        return sum((-1)**(size-1+j)*top[size-1][k]*minor(columns[:j]+columns[j+1:])
                   for j,k in enumerate(columns) if top[size-1][k])

    # Descend from derivative in w to derivative in x. Each nonzero
    # derivative is a single monomial, with coefficient one or two.
    sums = defaultdict(int)
    def gradient(columns,exps,sign):
        row = len(columns)-7
        if row<0:
            sums[exps] += sign*minor(columns)
            return
        for j,k in enumerate(columns):
            a,b = order[k]
            if row not in (a,b):
                continue
            var = a+b-row
            e = tuple(x+int(axis==var) for axis,x in enumerate(exps))
            coeff = 2 if a==b else 1
            gradient(columns[:j]+columns[j+1:],e,sign*coeff*(-1)**(len(columns)-1+j))

    gradient(tuple(range(10)),(0,0,0),1)
    assert all(sum(e)<=4 for e in sums)
    return {(a,b,c):F(sums[a,b,c],factor)
            for a in range(5) for b in range(5-a) for c in range(5-a-b)}


def plane_distance(triple):
    x,y,z = triple
    u = [a-b for a,b in zip(y,x)]
    v = [a-b for a,b in zip(z,x)]
    n = [u[i]*v[j]-u[j]*v[i] for i,j in ((1,2),(2,0),(0,1))]
    if not any(n):
        return F(0)
    return F(sum(a*b for a,b in zip(x,n))**2,sum(a*a for a in n))
