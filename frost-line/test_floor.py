"""Analytic triangle, degeneracies, dyadic bracket and scale controls."""
from fractions import Fraction as F

from floor_fit import fit, search, validate, GRID, RULES


def run():
    # Minimum width in a direction of unit L1 norm is 1/2. Indeed,
    # range(0,a,b) >= max(|a|,|b|) >= 1/2, attained by a=b=1/2.
    triangle = [[(F(x),F(0)),(F(y),F(0)),(F(3),F(0))]
                for x,y in ((0,0),(0,1),(1,0))]
    for rule in RULES:
        for scale in (F(1,2),F(1),F(2)):
            scaled = [[(x*scale,s*scale) for x,s in r] for r in triangle]
            boundary = int(scale*GRID/4)
            assert search(scaled,rule)==(boundary-1,boundary)
            assert validate(scaled,rule,boundary-1,boundary)==[1,0,0]
            assert fit(scaled,rule,scale/4)
            assert not fit(scaled,rule,scale/4-F(1,GRID))
    positive = [[(x,F(1,8)) for x,s in row] for row in triangle]
    assert search(positive,'zeros') is None
    assert search(positive,'floor') == (GRID//4-1,GRID//4)
    straight = [[(F(i),F(0)),(F(2-i),F(0)),(F(4),F(0))] for i in range(3)]
    assert all(search(straight,rule)==(0,0) for rule in RULES)
    print('PASS exact triangle, scale changes, constant and negative slopes, infeasible unchanged spreads')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
