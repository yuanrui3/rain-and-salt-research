"""Exact point-sampling probabilities for one invented orthographic footprint."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import ceil, comb, floor
from pathlib import Path


def edges(poly):
    return zip(poly, poly[1:] + poly[:1])


def side(a, b, p):
    return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])


def area(poly):
    return sum((x*v-y*u for (x,y), (u,v) in edges(poly)), Q(0))/2


def clip(poly, score):
    result = []
    for a, b in edges(poly):
        fa, fb = score(a), score(b)
        if fa >= 0:
            result.append(a)
        if fa*fb < 0:
            result.append(tuple(x+(y-x)*fa/(fa-fb) for x,y in zip(a,b)))
    return result


def footprint():
    def ground(x, y):
        return -Q(4, 5)*abs(x+y)

    triangle = [(Q(x), Q(y), ground(x, y)+gap) for x,y,gap in
                [(-32, 0, 23), (32, 0, 13), (20, 120, 42)]]
    cx, cy, cz = (sum(values)/3 for values in zip(*triangle))
    assert cz - ground(cx, cy) == Q(134, 15)
    result = triangle
    for slope in (Q(4, 5), Q(-4, 5)):
        result = clip(result, lambda p: slope*(p[0]+p[1])-p[2])
    shape = [(x,y) for x,y,z in result]
    assert area([(x,y) for x,y,z in triangle]) == 3840
    assert area(shape) == Q(2502840320, 2799849)
    return shape


def move(poly, dx, dy):
    return [(x+dx,y+dy) for x,y in poly]


def copies(poly, pitch, offsets):
    # For a point at offset + pitch*(i,j) + phase, solve for the
    # set of phases that put this point inside the footprint.
    for dx,dy in offsets:
        shape = move(poly, -dx, -dy)
        cells = [range(floor(min(axis)/pitch), ceil(max(axis)/pitch))
                 for axis in zip(*shape)]
        for i,j in product(*cells):
            yield move(shape, -pitch*i, -pitch*j)


def inverted(polys, pitch):
    moments = Counter({0: Q(1)})

    def visit(cell, start, k):
        for i in range(start, len(polys)):
            cut = cell
            for a,b in edges(polys[i]):
                cut = clip(cut, lambda p: side(a,b,p))
                if not cut:
                    break
            size = area(cut)
            assert size >= 0
            if size:
                moments[k] += size / pitch**2
                visit(cut, i+1, k+1)

    square = [(0,0), (pitch,0), (pitch,pitch), (0,pitch)]
    visit([(Q(x),Q(y)) for x,y in square], 0, 1)
    return [sum((-1)**(j-k)*comb(j,k)*moments[j] for j in range(k,len(moments)))
            for k in range(len(moments))]


def swept(polys, pitch):
    # Each nonvertical segment starts or ends a vertical interval.
    # Between crossings, the length at each multiplicity is affine.
    lines = [(Q(0),Q(pitch),Q(0),Q(y),0) for y in (0,pitch)]
    breaks = {Q(0), Q(pitch)}
    for poly in polys:
        for (x,y),(u,v) in edges(poly):
            left, right = max(Q(0), min(x,u)), min(Q(pitch), max(x,u))
            if left >= right:
                continue
            m = (v-y)/(u-x)
            lines.append((left, right, m, y-x*m, 1 if x<u else -1))
            breaks.update((left, right))
    for (a,b,m,c,_),(l,r,t,h,_) in combinations(lines, 2):
        if m != t:
            x = (h-c)/(m-t)
            if max(a,l) < x < min(b,r):
                breaks.add(x)
    tally = Counter()
    knots = sorted(breaks)
    for x,u in zip(knots, knots[1:]):
        mid = (x+u)/2
        events = sorted((m*mid+c,s) for l,r,m,c,s in lines if l<mid<r)
        last, depth = Q(0), 0
        for y,sign in events:
            level = max(0, min(pitch, y))
            tally[depth] += (u-x)*(level-last)
            depth += sign
            last = level
        assert depth == 0 and last == pitch
    return [tally[j]/pitch**2 for j in range(max(k for k,v in tally.items() if v)+1)]


def law(poly, offsets, pitch=40):
    assert all(side(a,b,p) >= 0 for a,b in edges(poly) for p in poly)
    polys = list(copies(poly, pitch, offsets))
    probs = inverted(polys, pitch)
    assert probs == swept(polys, pitch)
    assert min(probs) >= 0 and sum(probs) == 1
    assert sum(i*p for i,p in enumerate(probs)) == len(offsets)*area(poly)/pitch**2
    return probs


if __name__ == '__main__':
    shape = footprint()
    zero = (0,0)
    single = law(shape, [zero])
    assert single[0] == Q(7644003,16892000) and len(single) == 3
    assert law(shape, [zero], 20)[0] == 0
    repeat = law(shape, [zero, zero])
    assert repeat[::2] == single and not any(repeat[1::2])
    misses = [repeat[0], single[0]**2]
    for dx,dy in [(20,0), (0,20), (20,20)]:
        result = law(shape, [zero,(dx,dy)])
        assert result == law(move(shape,7,-11), [zero,(dx,dy)])
        assert result == law([(-y,x) for x,y in shape], [zero,(-dy,dx)])
        misses.append(result[0])
    text = Path(__file__).with_name('Phase.md').read_text()
    table = [line.split('|')[2].strip() for line in text.splitlines() if '| .' in line]
    assert table == [f'{float(x):.6f}'.lstrip('0') for x in misses]
    print('PASS exact footprint, sweep, intersections and phase table')
