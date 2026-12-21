"""Exact rational grouping and independent hemisphere integrals on invented lists."""
from collections import defaultdict
from fractions import Fraction as F
from math import fsum, pi
import numpy as np
from hemisphere import moment
from tilt import collect


def neg(n):
    return tuple(-x for x in n)


def dot(x, y):
    return sum(a*b for a,b in zip(x,y,strict=True))


def group(rows):
    coeff = defaultdict(lambda: [F(0)]*3)
    mass = 0
    for scale, field in rows:
        assert all(dot(n,n)==1 for n,w in field)
        d = [sum(w*n[j] for n,w in field) for j in range(3)]
        mass += scale*dot(d,d)
        for n,w in field:
            key = n if n[2] > 0 else neg(n)
            for j in range(3):
                coeff[key][j] += scale*w*d[j]
    return {k:v for k,v in coeff.items() if any(v)}, mass


def average(rows, h):
    return fsum(float(scale*a*b)*moment(n,m,h)
                for scale, field in rows for n,a in field for m,b in field)


def prepared(field):
    return ([tuple(map(float,n)) for n,w in field], [float(w) for n,w in field])


def check():
    z = (F(0),F(0),F(1))
    p = [(z,1)]
    q = [((F(3*i,5),F(12*j,25),F(16,25)), i*j)
         for i in (1,-1) for j in (1,-1)]
    a = p+q
    b = p+[(n,-w) for n,w in q]
    half = F(1,2)
    left = [(half,a),(half,b)]
    right = [(1,p)]
    comparison = left+[(-1,p)]
    assert group(comparison)==({},0)
    assert group([(1,q)])==({},0)
    for rows in (left, right, [(1,a)], [(1,b)], [(2,a),(3,b)]):
        coeff, mass = group(rows)
        assert mass == sum(dot(n,c) for n,c in coeff.items()) > 0
    # Opposite weights at opposite poles. Constancy with a nonzero vector.
    antipodal = [(1,p+[(neg(z),-1)])]
    assert group(antipodal)==({},4)
    assert abs(average(antipodal,z)-1/3)<1e-15
    # A tie in the signed aggregate of vector lengths does not suffice.
    tie = right+[(-1,[q[0]])]
    assert group(tie)[1]==0 and group(tie)[0]
    assert abs(average(tie,z)-average(tie,neg(z))) > .01
    for h in (z,neg(z),(1,0,0),(0,1,0),(.3,-.4,.8)):
        assert round(average(comparison,h),6)==.084560
        assert abs(average(comparison,h)-average([(1,q)],h)) < 1e-14
    assert abs(average(left,z)-average(left,neg(z))-1/3)<1e-14
    for u,v in ((a,b),(a,p),(q,p)):
        exact,_ = group([(1,u),(-1,v)])
        _,sites,weights = collect([(prepared(u),prepared(v))])
        for n, vec in zip(sites,weights,strict=True):
            key = tuple(F(float(t)).limit_denominator(100) for t in n)
            expected = list(map(float,exact.get(key,[0,0,0])))
            np.testing.assert_allclose(3*pi*vec,expected,rtol=0,atol=1e-14)
    print('PASS rational pooled coefficients, antipodes, variable endpoints and constant gap')


if __name__ == '__main__':
    check()
