from decimal import Decimal as D,localcontext
from fractions import Fraction as Q
from bounds import bracket_map,certify

with localcontext() as ctx:
    ctx.prec = 90
    for degree in (20,32,48):
        f = bracket_map(Q(1,2),Q(1,4),degree,35)
        for t in (1,1750,3600,7200):
            for delay in (Q(0),Q(t,3),Q(t)-Q(1,10**20)):
                lo,hi = f(t,(delay,delay))
                d = D(delay.numerator)/D(delay.denominator)
                x = Q(2*(((D(t)-d)/14400).exp()-1))
                assert lo<=x<=hi
                a,b = f(t,(max(Q(0),delay-Q(1,1000)),delay))
                assert a<=lo<=hi<=b
roots = [[(Q(10),Q(10)),(Q(20),Q(20))],[(Q(20),Q(20))]]
groups = [(80,80,[(0,0,1),(0,1,0)]),(90,90,[(0,0,0)])]
intervals,slots,error = certify(Q(1),Q(1),20,[100],roots,groups)
assert slots==[0,1] and 0<error<Q(1,10**20)
try:
    certify(Q(1),Q(1),20,[100],roots,groups[::-1])
except ArithmeticError:
    pass
else:
    raise AssertionError('Reversed ordering accepted')
print('Rational heat bounds, near cancellation and tied thresholds passed')
