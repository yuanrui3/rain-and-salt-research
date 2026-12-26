from fractions import Fraction as Q
from replay_witness import check,recover
from layout import ZERO,ONE,point


def replay(m,heats):
    return [[(200,int(h<=Q(i,4))) for i in range(1,4)]+[(255-int(15*h),1)]
            for h in heats]


def symbol(j,f):
    return (min(j,240),f) if f else (0,0)


records = [(ZERO,ONE),(point(Q(1,2)),ZERO),(ONE,ONE)]
best = (3,0,0,Q(0))
check({1:records},{1:[(best,True)]*3},replay,symbol)
for code,x in [(1,Q(0)),(2,Q(1,2)),(1,Q(3,4))]:
    try:
        recover(records,code,x)
    except ArithmeticError:
        continue
    raise AssertionError('Invalid witness accepted')
for row in [(best,False),((2,0,0,Q(0)),True)]:
    try:
        check({1:records},{1:[row]},replay,symbol)
    except AssertionError:
        continue
    raise AssertionError('Invalid distance accepted')
print('PASS witness replay, zero ownership and five corrupted witnesses')
