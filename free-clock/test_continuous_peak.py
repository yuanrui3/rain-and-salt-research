from decimal import Decimal as D
from fractions import Fraction as Q
from continuous_peak import peak,verify

a,b,c = (0,0),(1,0),(2,0)
field = {a:[(.1,)]*16,b:[(.4,)]*16,c:[(.5,)]*14+[(.9,)]*2}
w = peak([a,b,c],[field,field],1)
assert w==(.25,1,14,b,c)
def delay(h):
    return D(h.numerator)*10/h.denominator


def read(h,t):
    age = t-delay(h)
    return a if age<1 else b if age<2 else c


roots = [[(Q(1),Q(1)),(Q(2),Q(2))],[]]
args = ([0,1],7,3,roots,delay)
x,y,t = verify(w,*args,read)
assert 0<x<y<Q(1,7) and t<3
try:
    verify(w,*args,lambda h,t:b)
except AssertionError:
    pass
else:
    raise AssertionError('Unobserved peak accepted')
print('PASS continuous maximum, first site and same-time subcell observation')
