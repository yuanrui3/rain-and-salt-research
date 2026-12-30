"""Exhaustive alternatives with no directional or cost reductions."""
from fractions import Fraction as Q
from itertools import product
from choice_cost import minimum


def partitions(n):
    for cuts in product((0,1),repeat=n-1):
        yield tuple(sum(cuts[:i]) for i in range(n))


def states(prefix):
    for values in product((False,True),repeat=max(prefix)+1):
        yield tuple(values[k] for k in prefix)


def compare(weights,first,second):
    tables = list(product(states(first),states(second)))
    total = sum(weights)
    winners = []
    changed = 0
    for table in tables:
        scores = [Q(1,2)]
        for row in table:
            scores.append(Q(sum(w for w,bit in zip(weights,row) if bit),total))
        sent = list(map(float,scores))
        winners.append((sent.index(max(sent)),scores.index(max(scores))))
        changed += winners[-1][0] != winners[-1][1]
    differences = 0
    for initial in tables:
        best = [[2*total+1]*3 for _ in range(2)]
        for final,picks in zip(tables,winners):
            cost = sum(w for a,b in zip(initial,final)
                       for w,x,y in zip(weights,a,b) if x != y)
            for row,k in zip(best,picks):
                row[k] = min(row[k],cost)
        records = [(first,initial[0]),(second,initial[1])]
        for j,costs in enumerate(best):
            assert minimum(weights,records,rounded=(j==0)) == tuple(costs)
        differences += best[0] != best[1]
    return len(tables),len(tables)**2,changed,differences


def check():
    for w,expected in [
        ((1,), (4,16,0,0)),
        ((1,1), (36,400,0,0)),
        ((1,1,1), (324,10000,0,0)),
        ((1,)*4, (2916,250000,0,0)),
        ((1,2,3), (324,10000,0,0)),
        ((1,1,2**55), (324,10000,26,170))]:
        results = [compare(w,x,y) for x,y in product(partitions(len(w)),repeat=2)]
        assert tuple(map(sum,zip(*results))) == expected
    assert minimum((1,),[]) == (0,)
    try:
        minimum((1,1),[((0,0),(True,False))])
    except ValueError:
        pass
    else:
        raise AssertionError('inconsistent input accepted')
    heavy = 2**55
    w = (1,1,heavy)
    # Tied after rounding. The earlier route must lose its heavy member
    # because even the heavy member alone rounds to probability one.
    rows = [((0,1,2),(True,False,True)),((0,1,2),(True,True,True))]
    assert minimum(w,rows) == (2*heavy,0,heavy)
    assert float(Q(heavy,heavy+2)) == 1
    for h,cost in ((heavy-2,heavy-2),(heavy-4,1)):
        assert minimum((1,1,h),rows)[2] == cost
    big = 2**52
    one = [((0,1),(True,False))]
    assert minimum((big+1,big),one) == (0,big)
    assert minimum((big+1,big),one,rounded=False) == (big+1,0)
    assert minimum((big+1,big-1),one) == (big+1,0)
    assert minimum(w,rows,rounded=False) == (2*heavy,1,0)
    # A home tie and a single indistinguishable input pair.
    assert minimum((1,1),[((0,1),(False,True))]) == (0,1)
    assert minimum((1,1),[((0,0),(False,False))]) == (0,2)


if __name__ == '__main__':
    check()
    print('PASS complete table enumeration and fixed tie order')
