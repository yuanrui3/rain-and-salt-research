"""Test a common offset by integer event times and direct rational rounding."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product

SCALE = 10**6


def snap(x):
    x = F(x)
    if not 0<=x<=255:
        raise ValueError('invalid code')
    return (x*SCALE+F(1,2))//1


def intervals(values):
    """Yield start, stop, current codes and indices changed at start."""
    jumps = defaultdict(list)
    codes = []
    for i,n in enumerate(values):
        if type(n) is not int or not 0<=n<=255*SCALE:
            raise ValueError('expected nonnegative scaled integer codes')
        whole,part = divmod(n,SCALE)
        codes.append(whole)
        if part:
            jumps[SCALE-part].append(i)
    start,changed = 0,tuple(range(len(codes)))
    for end in sorted(jumps):
        yield start,end,tuple(codes),changed
        changed = tuple(jumps[end])
        for i in changed:
            codes[i] += 1
        start = end
    yield start,SCALE,tuple(codes),changed


def discrepancy(values):
    # Integrate the set on which any rounded cell differs, directly on
    # the joint partition for both the exact and snapped observations.
    other = [F(snap(x),SCALE) for x in values]
    cuts = sorted({F(0),F(1)}|{1-x%1 for x in [*values,*other]})
    width = sum(b-a for a,b in zip(cuts,cuts[1:])
                if any(int(x+a)!=int(y+a) for x,y in zip(values,other)))
    assert width<=sum(abs(x-y) for x,y in zip(values,other))<=F(len(values),2*SCALE)
    return width


def test():
    n = 0
    for row in product((F(0),F(1,4),F(1,2),F(3,4),F(1),F(255)),repeat=4):
        end,previous = 0,None
        for start,stop,codes,changed in intervals(map(snap,row)):
            assert start==end and start<stop<=SCALE
            end = stop
            assert changed==tuple(i for i in range(4) if previous is None or previous[i]!=codes[i])
            for u in (F(start,SCALE),F(start+stop,2*SCALE),F(stop*2-1,2*SCALE)):
                assert codes==tuple(int(x+u) for x in row)
            previous = codes
        assert end==SCALE
        n += 1
    # A value just below an integer moves the cut at the start of the
    # offset domain. A value just above moves the one at its far end.
    half = F(1,2*SCALE)
    grid = [F(m)+j*half/2 for m in (1,17,254) for j in range(-3,4)]
    for a,b in product(grid,repeat=2):
        discrepancy([a,b])
    assert discrepancy([1-half,1+half/2])==half*F(3,2)
    assert snap(half)==1 and snap(1-half)==SCALE
    assert snap(half/2)==0 and snap(1+half/2)==SCALE
    print('PASS',n,'joint records and',len(grid)**2,'perturbation pairs')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
