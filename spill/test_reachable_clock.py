"""Independent per-site replay, affine intersections and exact interval certificates."""
from fractions import Fraction as F
from random import Random
from itertools import product,combinations

from reachable_clock import fixed,bracket
from clock_fit import solve


def intervals(r,b,ranks):
    rows = {}
    for site in range(1,max(ranks)+1):
        j = None
        for k,h in enumerate(ranks):
            if h>=site:
                j = k
                total = ref = 0
            elif j is not None:
                total += r[k-1]
                ref += b[k-1]
            if j is not None:
                rows[j,k,site] = (total,ref)
    return rows


def optimum(rows):
    lines = {(0,0)}
    for x,y in rows.values():
        lines.update(((x,-y),(-x,y)))
    crossing = {F(0)}
    for (c,m),(d,n) in combinations(lines,2):
        if m!=n:
            crossing.add(F(d-c,m-n))
    return min(max(c+m*t for c,m in lines) for t in crossing if t>=0)


def check(r,b,ranks):
    rows = intervals(r,b,ranks)
    for a in (F(0),F(2,3),F(1),F(3)):
        p = fixed(r,b,ranks,a)
        assert p.error==max((abs(x-a*y) for x,y in rows.values()),default=0)
        if p.error:
            x,y = rows[p.start,p.stop,p.site]
            assert abs(x-a*y)==p.error
            assert p.gradient==(-y if x>a*y else y)
    opt = optimum(rows)
    a,lower,upper = bracket(r,b,ranks,9)
    assert lower<=opt<=upper==fixed(r,b,ranks,a).error
    assert upper-lower<=F(sum(b)*sum(r),512*min((y for y in b if y),default=1))
    assert opt<=solve(r,b)[1]


def controls():
    rates = (2,0,0,2)
    clock = (1,)*4
    assert solve(rates,clock)==(F(2,3),F(4,3))
    # Wet ticks 1 and 2. Check returns at both 3 and 4.
    ranks = (1,1,1,0,0)
    assert fixed(rates,clock,ranks,F(2,3)).error==F(2,3)
    assert fixed(rates,clock,ranks,1).error==1
    for pattern,a,d in [((1,0,1,1,0),2,0),((2,0,1,1,0),1,1)]:
        assert optimum(intervals(rates,clock,pattern))==d
        assert fixed(rates,clock,pattern,a).error==d
        assert fixed(rates,clock,pattern,F(2,3)).error==F(4,3)
        assert bracket(rates,clock,pattern,8)==(a,d,d)
    check((F(1,3),F(2,5),0),(0,F(1,2),F(2,3)),(3,2,0,1))
    for args in [((1,),(1,),(1,),1),((1,),(1,),(-1,0),1),((1,),(1,),(1,0),-1)]:
        try:
            fixed(*args)
        except ValueError:
            continue
        raise AssertionError('invalid clock accepted')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    controls()
    rng = Random(781034)
    for n in range(4,11):
        for _ in range(20):
            r,b = ([F(rng.randrange(5),rng.randrange(1,5)) for _ in range(n)] for row in range(2))
            check(r,b,[rng.randrange(7) for _ in range(n+1)])
    count = 0
    for n in (1,2,3):
        for ranks in product(range(3),repeat=n+1):
            for r,b in product(product(range(2),repeat=n),repeat=2):
                check(r,b,ranks)
                count += 1
    print(count,'realized histories, witnesses, slopes and brackets checked')
