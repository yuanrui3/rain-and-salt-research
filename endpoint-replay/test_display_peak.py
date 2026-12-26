from display_peak import peak,verify_transition,conclusion
from fractions import Fraction as F

a,b,c = (2,0),(1,0),(0,0)
fields = {a:[(.1,)]*16,b:[(.2,)]*16,c:[(.1,)]*15+[(.8,)]}
steps = [[(0,a,b)],[(3,b,c),(1,b,c)]]
w,u = peak(steps,(fields,fields),1)
assert w[1:]==(1,1,15,b,c) and abs(u-.3)<1e-15
raw = [(F(i,10),F(i,10)) for i in range(1,10)]
cuts = [raw[2],raw[6]]
def read(x,k):
    assert k==1 and F(6,10)<x<F(8,10)
    return b if x<=F(7,10) else c
verify_transition(w,cuts,raw,read)
try:
    verify_transition(w,cuts,raw,lambda x,k:c)
except AssertionError:
    pass
else:
    raise AssertionError('Corrupt witness accepted')
assert conclusion(.3,.4,.4)=='Below reachable bound'
assert conclusion(.3,.3,.4)=='Below tested table only'
assert conclusion(.3,.3,.3+5e-13)=='No strict gain shown'
try:
    conclusion(.4,.3,.31)
except ArithmeticError:
    pass
else:
    raise AssertionError('Contradiction accepted')
print('PASS branch maximum, deterministic tie, neighbor replay, comparison scope')
