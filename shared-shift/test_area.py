"""Check synthetic area certificates against hand cases and every fine square."""
from collections import Counter
from itertools import product
from random import Random

from area import cover, ranges, sweep


def brute(fields, depth):
    n = 1<<depth
    def sample(row, i, j):
        # Evaluate in the monomial basis on the entire square.
        a,b,c,d = row
        return (a*n*n + (b-a)*n*i + (c-a)*n*j + (d-b-c+a)*i*j)
    def label(i,j,row):
        values = {sample(row,i+u,j+v) for u,v in product(range(2), repeat=2)}
        return '0' if values == {0} else '+' if min(values)>=0 else '-' if max(values)<=0 else '?'
    return Counter(''.join(label(i,j,r) for r in fields) for i,j in product(range(n), repeat=2))


def equal(fields, depth):
    got = cover(fields,depth)
    assert got == sweep(fields,depth) == brute(fields,depth)
    return got


def manufactured():
    x = (-1,1,-1,1)
    y = (-1,-1,1,1)
    saddle = (1,-1,-1,1)
    zero = (0,)*4
    assert equal([zero]*4, 3) == {'0000':64}
    assert equal([x,y,saddle,zero],3) == {s:16 for s in ('--+0','-+-0','+--0','+++0')}
    assert ranges({'00+?':9},(0,1)) == {s:(0,0) for s in ('++','+-','-+','--')}
    # Each field attains both signs, but these two never prefer the same side.
    no = equal([x,tuple(-v for v in x)],3)
    assert ranges(no,(0,1)) == {'++':(0,0), '+-':(32,32), '-+':(32,32), '--':(0,0)}
    # A common win inside a vertical strip, missed by all four corners.
    thin = [(-3,7,-3,7),(6,-4,6,-4)]
    assert all(min(v) < 0 for v in zip(*thin,strict=True))
    lo,hi = ranges(equal(thin,4),(0,1))['++']
    assert 0 < 10*lo < 3*256 < 10*hi
    # Opposite sides of a diagonal, with exactly one unresolved cell per strip.
    diagonal = [(0,1,-1,0)]
    assert equal(diagonal,4) == {'+':120,'-':120,'?':16}
    # A zero edge has no area. An all-zero field stays tied on the whole square.
    assert equal([(0,0,0,-2),zero],3) == {'-0':64}


def projections():
    # One diagonal and its negative, a horizontal third, a tied comparison.
    # The diagonal and horizontal boundary each cut exactly one row of n
    # cells in total. One cell is cut by both.
    fields = [(0,1,-1,0),(0,-1,1,0),(-1,-1,2,2),(0,0,0,0)]
    for depth in (8,12):
        n = 2**depth
        bins = cover(fields, depth)
        assert bins == sweep(fields, depth)
        assert ranges(bins,(0,))['+'] == (n*(n-1)//2, n*(n+1)//2)
        assert ranges(bins,(2,))['-'] == (n*(n//3), n*(n//3+1))
        assert sum(v for k,v in bins.items() if '?' in k) == 2*n-1
        assert all(k[-1] == '0' for k in bins)


def faults():
    for fn,args in ((cover,([],1)), (cover,([(1,2,3,4)],-1)),
                    (sweep,([(1,2,3,4)],13)), (sweep,([(1,0,2,0.5)],2)),
                    (cover,([(1,2,3)],2)), (ranges,({'??':1},(1,1))),
                    (ranges,({'??':1},(-1,))), (ranges,({'!':1},(0,)))):
        try:
            fn(*args)
        except ValueError:
            pass
        else:
            raise AssertionError('bad input accepted')


def run():
    manufactured()
    projections()
    faults()
    for values in product((-1,0,1), repeat=4):
        equal([values], 3)
    rng = Random(19208)
    for trial in range(80):
        fields = [tuple(rng.randrange(-9,10) for _ in range(4)) for _ in range(4)]
        last = None
        for d in range(5):
            bins = equal(fields,d)
            limits = ranges(bins,(0,1,2,3))
            if last is not None:
                for word,(a,b) in limits.items():
                    assert 4*last[word][0] <= a <= b <= 4*last[word][1]
            last = limits
        assert cover([tuple((1<<200)*v for v in row) for row in fields],4) == bins
        assert sweep([(a,c,b,d) for a,b,c,d in fields],4) == bins
    print('PASS hand cases, 81 scalar grids and 80 sets of four fields at five depths')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
