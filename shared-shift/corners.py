"""Compare two exact constructions of nine shared-translation loss differences."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys

from area import cover, sweep

SHIFT = Path(__file__).resolve().parents[1]/'shift'
original_path = list(sys.path)
try:
    sys.path.insert(0,str(SHIFT))
    import geometry
    from audit import UNIT, loss_grids
finally:
    # The original scorer imports its own contact folder. Keep this
    # directory's plotting and verification modules first on return.
    sys.path[:] = original_path

POINTS = tuple(product((-1,0,1), repeat=2))
QUADRANTS = tuple(product((-1,1), repeat=2))


def reference_first(fields):
    scale, (a,b,r) = geometry.scaled(*fields)
    def crop(v,x,y):
        return v[:,1+x:16+x,1+y:12+y]
    def diff(v):
        return v[1]-v[0]
    p,q = [16*diff(crop(v,0,0)) for v in (a,b)]
    out = {}
    for x,y in POINTS:
        z = diff(9*crop(r,0,0) + 3*crop(r,x,0) + 3*crop(r,0,y) + crop(r,x,y))
        out[x,y] = int(((p-z)**2).sum()-((q-z)**2).sum())
    return out, geometry.SITES*(16*scale)**2


def corners(*fields):
    model = geometry.Bounds(*fields)
    # Interpolate whole-cell differences of losses. Summing over the two
    # branch contributions uses one shift for both.
    grid = loss_grids(*fields).sum(axis=(2,3))
    denominator = 16*geometry.SITES*UNIT**2
    expected, divisor = reference_first(fields)
    result = {}
    for x,y in POINTS:
        value = 0
        for i,j in POINTS:
            # Tent weights centred at x/4 and y/4, each scaled by four.
            u = max(0, 4-abs(4*i-x))
            v = max(0, 4-abs(4*j-y))
            value += u*v*int(grid[i+1,j+1])
        assert value*divisor == expected[x,y]*denominator
        result[x,y] = value
    for i,extrema in ((0,(result[0,0],)*2),
                      (geometry.GRID//4,(min(result.values()),max(result.values())))):
        assert tuple(Fraction(v,denominator) for v in extrema) == tuple(
            Fraction(v,model.denominator) for v in model.integers('common', i))
    return result, denominator


def area(fields, depth):
    from collections import Counter
    total = Counter()
    for x,y in QUADRANTS:
        rows = [(t[0,0], t[x,0], t[0,y], t[x,y]) for t in fields]
        boxes = cover(rows, depth)
        assert boxes == sweep(rows, depth)
        total.update(boxes)
    assert sum(total.values()) == 4**(depth+1)
    return total
