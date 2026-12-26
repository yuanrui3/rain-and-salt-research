from fractions import Fraction as Q
from itertools import combinations,combinations_with_replacement
from layout import point,ZERO,ONE
from lengths import bounds,merged,outward,witness


def reject(fn,*args):
    try:
        fn(*args)
    except (ValueError,ArithmeticError):
        return
    raise AssertionError('Invalid interval accepted')


grid = [point(Q(i,6)) for i in range(7)]
cases = 0
for intervals in combinations_with_replacement(combinations(grid,2),3):
    direct = sum(any(l[0]<p[0]<=r[0] for l,r in intervals) for p in grid)
    assert bounds(reversed(intervals))==(Q(direct,6),)*2
    cases += 1
assert bounds([])==(0,0)
assert witness(ZERO,ZERO)==0 and witness(ZERO,ONE)==Q(1,10)
assert witness(point(Q(3,10)),point(Q(4,10)))==Q(31,100)
tiny = Q(1,10**23)
a = (Q(1,4)-tiny,Q(1,4)+tiny)
assert bounds([(ZERO,a),(a,ONE)])==(1,1)
assert bounds([(a,ONE)])==(1-a[1],1-a[0])
assert outward(bounds([(a,ONE)]))==('0.749999999999999','0.750000000000001')
assert outward(bounds([(ZERO,ONE)]))==('1.000000000000000','1.000000000000000')
reject(bounds,[(ZERO,ZERO)])
reject(bounds,[(ZERO,a),((a[0],a[1]),ONE)])
reject(bounds,[(ZERO,(Q(1,4),Q(1,3)))])
reject(witness,ZERO,point(Q(1,10**41)))
print(cases,'three-interval unions checked by exact grid occupancy')
