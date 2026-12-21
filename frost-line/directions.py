"""Check whether feasible planar lines can even share a direction."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import sys

from floor_fit import boxes, search, independent, GRID, RULES
from measure import read, HERE, BANDS
from geometry import edge, coefficients, solve, clip
from check import check, possible
from spread import slope_test

PAIRS = BANDS[:3]


def slope_interval(rects):
    # The lower intercept y_min - m*x_max of every rectangle must be
    # at most every upper intercept y_max - m*x_min.
    lo,hi = F(0),None
    for (_,X),(y,_) in rects:
        for (x,_),(_,Y) in rects:
            if X>x:
                lo = max(lo,F(y-Y,X-x))
            elif X<x:
                bound = F(y-Y,X-x)
                hi = bound if hi is None else min(hi,bound)
            else:
                assert y<=Y
    assert hi is not None and 0<lo<=hi
    for m in (lo,hi):
        a,b = intercept(rects,m)
        assert a==b
    return lo,hi


def intercept(rects,m):
    return max(y-m*X for (_,X),(y,_) in rects),min(Y-m*x for (x,_),(_,Y) in rects)


def pair_cycles(data):
    # Alternative direction test, intersecting only two-edge cycle cuts.
    vertices = [tuple(F(i==j) for j in range(3)) for i in range(3)]
    cuts = list(vertices)
    while vertices:
        w = tuple(sum(v)/len(v) for v in zip(*vertices))
        for i,j in PAIRS:
            a,p = edge(data,w,i,j)
            b,q = edge(data,w,j,i)
            if a+b<0:
                cut = coefficients(data,[(i,j,p),(j,i,q)])
                cuts.append(cut)
                vertices = clip(vertices,cut)
                break
        else:
            assert min(w)>0
            return True
    assert not possible([(a-c,b-c,c) for a,b,c in cuts])
    return False


def projection(data, pair):
    i,j = pair
    return [(r[i],r[j]) for r in data]


def analyze(data):
    # A single strict separation fixes all three relative signs.
    if not any(all(a[1]<b[0] for a,b in zip(u,v)) for u in data for v in data):
        return 'unresolved',F(0)
    planes = [projection(data,p) for p in PAIRS]
    assert not check(data,*solve(data))
    assert all(check(plane,*solve(plane)) for plane in planes)
    (a,A),(b,B),(c,C) = map(slope_interval,planes)
    low,high = max(a*c,b),min(A*C,B)
    assert pair_cycles(data)==(low<=high)
    if low>high:
        return 'direction_gap',low-high
    # m02=m01*m12. Choose the midpoint of the common slope interval.
    m02=(low+high)/2
    m01=max(a,m02/C)
    m12=m02/m01
    assert a<=m01<=A and c<=m12<=C and b<=m02<=B
    (l,L),(p,P),(q,Q) = [intercept(x,m) for x,m in zip(planes,(m01,m02,m12))]
    assert l<=L and p<=P and q<=Q
    # For shared offsets c02=m12*c01+c12 must hold.
    gap = max(p,m12*l+q)-min(P,m12*L+Q)
    assert gap>0
    return 'offset_gap_at_witness',gap


def run(folder):
    name='mars_hot_5.txt'
    digest, = [line.split()[0] for line in (HERE/'inputs.txt').read_text().splitlines()
               if line.split()[1]==name]
    rows = read(folder/name,digest)
    prior = [s.split() for s in (HERE/'floors.txt').read_text().splitlines() if s.startswith(name+' ')]
    print('rule low_01 low_02 low_12 low_joint gap_lower gap_upper diagnostic gap')
    for rule,saved in zip(RULES,prior,strict=True):
        assert saved[1]==rule and saved[4:7]==['0','0','0']
        joint = int(saved[2])
        lows = []
        for pair in PAIRS:
            low,high = search(projection(rows,pair),rule)
            assert low+1==high<=joint
            for n in (low,high):
                e = F(n,GRID)
                rec = independent(rows,rule,e)
                assert slope_test(rec,pair,F(1)) == (n==high)
                data = projection(boxes(rows,rule,e),pair)
                assert check(data,*solve(data)) == (n==high)
            lows.append(low)
        label,gap = analyze(boxes(rows,rule,F(joint,GRID)))
        diff = joint-max(lows)
        print(rule,*lows,joint,diff-1,diff+1,label,f'{float(gap):.12g}')


if __name__ == '__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Run with assertions and the directory of six text files')
    run(Path(sys.argv[1]))
