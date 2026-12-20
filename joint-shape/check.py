"""Certify exact primal and dual solutions independently of the optimizer."""
from itertools import combinations
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def nonnegative(x, z, zero):
    # Check every nonempty subset, recomputing differences from scratch.
    for k in range(1,len(x)+1):
        for ids in combinations(range(len(x)), k):
            a = [x[i] for i in ids]
            b = [z[i] for i in ids]
            for m in range(1,k):
                b = [(b[i+1]-b[i])/(a[i+m]-a[i]) for i in range(k-m)]
            assert not b[0]<zero


def verify(x,y,answer,one):
    r,z,q = answer
    zero = one-one
    assert len(x) == len(y) == len(z) == len(q) and len(y)>0
    assert all(t>zero for t in y) and all(x[i]<x[i+1] for i in range(len(x)-1))
    assert r == max(abs(a-b)/a for a,b in zip(y,z)) and r < one
    nonnegative(x,z,zero)
    assert not one < sum((abs(a)*b for a,b in zip(q,y)),zero)
    assert sum((a*b for a,b in zip(q,y)),zero) == r
    # Multiply signed weights by one more Newton factor at each iteration.
    work = list(q)
    for knot in x:
        assert not zero < sum(work,zero)
        work = [(a-knot)*b for a,b in zip(x,work)]


def high_precision(x,y,answer):
    r,z,q = answer
    def cast(v):
        if isinstance(v,F):
            return D(v.numerator)/D(v.denominator)
        return cast(v.a) + D(3).sqrt()*cast(v.b)
    with localcontext() as ctx:
        ctx.prec = 80
        t = D('1e-20')
        a,b,c,w = [list(map(cast,row)) for row in (x,y,z,q)]
        assert abs(max(abs(v-u)/u for u,v in zip(b,c))-cast(r)) <= t
        assert abs(sum(u*v for u,v in zip(b,w))-cast(r)) <= t
        assert sum(u*abs(v) for u,v in zip(b,w)) <= 1+t
        # Check all inequalities directly via barycentric sums.
        for n in range(1,len(x)+1):
            for ids in combinations(range(len(x)), n):
                vals = []
                for i in ids:
                    value = c[i]
                    for j in ids:
                        if i != j:
                            value /= a[i]-a[j]
                    vals.append(value)
                assert sum(vals) >= -t
        for k in range(len(x)):
            column = []
            for i in range(len(x)):
                v = w[i]
                for knot in a[:k]:
                    v *= a[i]-knot
                column.append(v)
            assert sum(column) <= t
