from decimal import Decimal as D,localcontext
from fractions import Fraction as Q
from age_path import age_path,group_events,witness_heats


def pair(x):
    return Q(x),Q(x)


roots = [[pair(1),pair(2),pair(3)],[pair(2),pair(4)]]
def sample(t):
    return tuple(sum(t>=x for x,y in row) for row in roots)


def label(x,y):
    return (x,y) if y else (0,0)


events,labels,raw,indices = age_path(roots,5,label,sample)
assert labels==[(0,0),(2,1),(3,1),(3,2)]
assert raw==[(0,0),(1,0),(2,1),(3,1),(3,2)] and indices==[1,2,3]
with localcontext() as ctx:
    ctx.prec = 70
    def delay(x):
        return (1+D(x.numerator)/x.denominator).ln()*1000
    for i,j in enumerate(indices):
        a,b,t = witness_heats(3,roots,j,5,delay)
        assert 0<a<b<Q(1,3) and 0<t<5
        assert label(*sample(t-delay(a)))==labels[i+1]
        assert label(*sample(t-delay(b)))==labels[i]
for bad in [[[(Q(1),Q(2))],[pair(2)]],[[pair(5)],[]]]:
    try:
        group_events(bad,5)
    except ArithmeticError:
        continue
    raise AssertionError('Ambiguous roots accepted')
print('PASS raw and canonical age changes, simultaneous events and subcell witnesses')
