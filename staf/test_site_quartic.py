"""Exact synthetic cases for lighting geometry. No data downloads."""
from fractions import Fraction as F
from itertools import product
from math import prod
from random import Random

from site_audit import expand, plane_distance
from site_identity import direct
from site_quartic import (INDICES, ORIGIN, decision, evaluate, integer_grid,
                          interpolate, plane_square, radical, sign)


def polynomial_tests():
    assert len(INDICES)==35
    cone = [(x,s*y,z) for x,y,z in [(-3,4,5),(-4,3,5),(-5,12,13)] for s in (-1,1)]
    axial = cone[:-1]+[(0,0,1)]
    flat = [(i,i*i,1) for i in range(6)]
    assert evaluate(cone)==(12,('zero',)*3,(15,)*3)
    assert evaluate(axial)==(14,('certified',)*3,(15,)*3)
    assert evaluate(flat)==(0,('zero',)*3,(15,)*3)
    # A genuine shift of the cone makes a zero exactly one unit from the origin.
    shifted = [(x,y+1,z) for x,y,z in cone]
    p = interpolate(shifted)
    assert p[ORIGIN] and direct(shifted,(0,1,0))==0
    assert decision(p,F(1)) == 'zero'
    assert decision(p,F(1,4)) == 'unresolved'
    assert decision(p,F(25,16)) == 'bracket'
    # Direct signs on rays with a common integer rescaling.
    scaled = [tuple(4*x for x in row) for row in shifted]
    assert direct(scaled,(0,5,0))*direct(scaled,(0,0,0)) < 0
    assert direct(scaled,(0,4,0)) == 0
    rng = Random(641)
    for trial in range(10):
        points = [(F(rng.randint(-47,47),2**(i+2)),F(rng.randint(-23,23),3),i+1)
                  for i in range(6)]
        poly = interpolate(points)
        assert poly == expand(points)
        grid,scale = integer_grid(points)
        for site in ((5,6,7),(-1,0,2),(0,0,-3),(1,-5,1)):
            value = sum(x*prod(a**j for a,j in zip(site,key)) for key,x in poly.items())
            assert value*scale**12 == direct(grid,tuple(x*scale for x in site))
        other = interpolate([points[1],points[0],*points[2:]])
        assert all(other[k] == -poly[k] for k in INDICES)
        ref = evaluate(points)
        assert evaluate([(-3*z,3*x,3*y) for x,y,z in points[::-1]]) == ref
    decimal_input = [(x/7,y/11,z/13) for x,y,z in axial]
    exact = [[F.from_float(x) for x in p] for p in decimal_input]
    assert evaluate(iter(decimal_input)) == evaluate(exact)
    assert interpolate(decimal_input) == expand(exact)
    for bad in [cone[:5],cone+[(0,0,3)],cone[:-1]+[cone[0]],cone[:-1]+[(0,0,0)]]:
        try:
            integer_grid(bad)
        except AssertionError:
            continue
        raise AssertionError('invalid geometry accepted')


def decisions():
    # Exercise the bound separately from the determinant construction.
    p = dict.fromkeys(INDICES,0)
    p[ORIGIN] = 1
    p[1,0,0] = -1
    assert decision(p,F(0)) == 'certified'
    assert decision(p,F(1)) == 'zero'
    assert decision(p,F(2)) == 'bracket'
    p[1,0,0] = 0
    p[1,1,0] = -4
    assert decision(p,F(1)) == 'unresolved'  # all six axis values are positive
    assert decision(p,F(1,5)) == 'certified'
    p[1,1,0] = 0
    p[4,0,0] = -4
    assert decision(p,F(1,2)) == 'zero'
    assert decision(p,F(1,2)-F(1,10**50)) == 'certified'
    assert decision(p,F(1,2)+F(1,10**50)) == 'bracket'
    for a,b,d in product(range(-5,6),range(-5,6),range(6)):
        assert radical(a,b,F(d*d,9)) == sign(3*a+b*d)
    assert radical(3,-2,F(2))==1 and radical(7,-5,F(2))==-1


def plane_tests():
    line = [(1,0,2),(1,1,2),(1,2,2)]
    plane = [(0,0,2),(1,0,2),(0,1,2)]
    assert plane_square(line) == plane_distance(line) == 0
    assert plane_square(plane) == plane_distance(plane) == 4
    # The nearest lamp has norm 100. The plane z=1 touches the 1% ball.
    tri = [(100,0,1),(0,100,1),(-100,0,1)]
    lamps = tri+[(0,0,100),(0,-101,3),(100,34,4)]
    assert plane_square(tri) == plane_distance(tri) == 1
    assert evaluate(lamps) == (15,('certified','zero','unresolved'),(9,6,2))
    # The 1% witness also lies in the larger ball. Keep its separate
    # axis search outcome distinct from that logical implication.
    assert direct(lamps,(0,0,1)) == 0
    assert all(direct(lamps,site)*direct(lamps,ORIGIN)>0 for site in
               ((5,0,0),(-5,0,0),(0,5,0),(0,-5,0),(0,0,5),(0,0,-5)))


if __name__ == '__main__':
    polynomial_tests()
    decisions()
    plane_tests()
    print('PASS 35 coefficients, two determinants, conic, axial, boundary and plane checks')
