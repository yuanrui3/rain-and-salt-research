"""Check the geometric test on artificial cases, including a matching obstruction."""
from fractions import Fraction as Q
from itertools import combinations, product

from boxes import check_optima, feasible
from triplets import solve


def verify(rows):
    _, ((u,_,_), (v,_,_)) = solve(rows)
    check_optima(rows,u,v[::-1])
    return u,v[::-1]


def reject(rows,u,v,label):
    try:
        check_optima(rows,u,v)
    except ArithmeticError as exc:
        if str(exc)!=label:
            raise
        return
    raise AssertionError('incorrect optimum accepted')


def run():
    a = [(0,1),(1,1),(50,1)]
    b = [(0,1),(50,1),(51,1)]
    # The two clusters fit in short intervals. The visit with two points
    # on the left requires two boxes there. The other needs two on the right.
    rows = [a,b,a,b,a]
    assert not feasible(rows,(1,0))
    assert feasible(rows,(Q(49,2),0))
    assert not feasible(rows,(Q(49,2),0),strict=0)
    assert not feasible(rows,(25,0),strict=1)
    assert verify(rows)==((Q(49,2),0),)*2

    up = [(1,1),(11,2),(21,3)]
    down = [(1,3),(11,2),(21,1)]
    rows = [up,up,down,up,up]
    u,v = verify(rows)
    assert u==(0,1) and v==(10,0)
    reject(rows,(0,0),v,'unattainable')
    reject(rows,(1,1),v,'priority can improve')
    reject(rows,u,(11,0),'other channel can improve')

    # Repeated visits in different order, including unequal support sizes.
    points = [(Q(1,10),1),(Q(1,10),3),(Q(11,10),3),(Q(21,10),2)]
    choices = [s for k in (1,2,3) for s in combinations(points,k)]
    count = 0
    for left,right in product(choices,repeat=2):
        verify([left,right,points[:1],points[-1:],points[1:2]])
        count += 1
    assert count==196
    print('PASS 196 unequal or tied support comparisons, matching obstruction and strict optima')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
