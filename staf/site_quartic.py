"""Exact site polynomial from a total-degree Newton interpolation."""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, lcm, prod

from site_identity import direct, determinant

ORIGIN = (0,0,0)
INDICES = tuple(v for v in product(range(5),repeat=3) if sum(v)<=4)
RADII = (F(0), F(1,100), F(1,20))


def integer_grid(points):
    lamps = [tuple(F(x) for x in p) for p in points]
    assert len(lamps) == len(set(lamps)) == 6
    assert all(len(p)==3 and any(p) for p in lamps)
    scale = lcm(*(x.denominator for p in lamps for x in p))
    return [tuple(int(x*scale) for x in p) for p in lamps],scale


def binomial(n):
    # Coefficients of x choose n, in increasing order.
    values = [F(1)]
    for i in range(n):
        values = [(a-i*b)/(i+1) for a,b in zip([F(0)]+values,values+[F(0)])]
    return values


def interpolate(points):
    lamps,scale = integer_grid(points)
    y = {v:direct(lamps,tuple(scale*x for x in v)) for v in INDICES}
    out = dict.fromkeys(INDICES,F(0))
    basis = [binomial(j) for j in range(5)]
    for v in INDICES:
        box = list(product(*(range(x+1) for x in v)))
        diff = sum(y[u] * (-1)**(sum(v)-sum(u)) * prod(comb(i,j) for i,j in zip(v,u))
                   for u in box)
        for u in box:
            out[u] += diff*prod(basis[i][j] for i,j in zip(v,u))
    assert all(x.denominator==1 for x in out.values())
    return {key:value/scale**12 for key,value in out.items()}


def sign(x):
    return int(x>0)-int(x<0)


def radical(a,b,t):
    """Sign of a + b sqrt(t), exactly."""
    assert t>=0
    if b==0 or t==0:
        return sign(a)
    if a==0 or sign(a)==sign(b):
        return sign(b)
    return sign(a)*sign(a*a-b*b*t)


def decision(poly,t):
    assert t>=0
    c = poly[ORIGIN]
    _,b1,b2,b3,b4 = [sum(abs(x) for u,x in poly.items() if sum(u)==j) for j in range(5)]
    left = abs(c)-t*(b2+t*b4)
    if left>0 and left**2 > t*(b1+t*b3)**2:
        return 'certified'
    signs = {sign(c)}
    for axis in range(3):
        p = [poly[tuple(j if a==axis else 0 for a in range(3))] for j in range(5)]
        for direction in (-1,1):
            signs.add(radical(c+t*(p[2]+t*p[4]),direction*(p[1]+t*p[3]),t))
    if 0 in signs:
        return 'zero'
    return 'bracket' if len(signs)>1 else 'unresolved'


def plane_square(triple):
    # Integer grid. Changes in determinant from three unit steps give its gradient.
    c = determinant(triple)
    diffs = [determinant([[x-int(i==j) for j,x in enumerate(p)] for p in triple])-c
             for i in range(3)]
    den = sum(x*x for x in diffs)
    if den == 0:
        assert c==0
        return F(0)
    return F(c*c,den)


def evaluate(points):
    from site_audit import expand, plane_distance
    points = list(points)
    grid,scale = integer_grid(points)
    polynomial = interpolate(points)
    assert polynomial == expand(points)
    distances = {p:sum(x*x for x in p) for p in grid}
    nearest = F(min(distances.values()),scale**2)
    six = [decision(polynomial,e*e*nearest) for e in RADII]
    safe = [0]*len(RADII)
    general = 0
    for quartet in combinations(grid,4):
        volume = determinant([(*p,1) for p in quartet])
        a,b,c,d = quartet
        u,v,w = [tuple(x-y for x,y in zip(p,d)) for p in (a,b,c)]
        assert volume == sum(u[i]*(v[(i+1)%3]*w[(i+2)%3]-v[(i+2)%3]*w[(i+1)%3])
                             for i in range(3))
        general += int(volume!=0)
        radius2 = min(distances[p] for p in quartet)
        margins = []
        for tri in combinations(quartet,3):
            d = plane_square(tri)
            assert d==plane_distance(tri)
            margins.append(d)
        for i,e in enumerate(RADII):
            safe[i] += int(min(margins)>e*e*radius2)
    return general,tuple(six),tuple(safe)
