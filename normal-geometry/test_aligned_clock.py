from fractions import Fraction as Q
from math import ceil,exp,expm1,fsum
from aligned_clock import index,estimate,observation

# exp(b*4504/3600) > 1+b/a implies Tmax < 4504.
a,b = Q(5243,8500),Q(41652,104650)
term = total = Q(1)
for k in range(1,13):
    term *= b*4504/(3600*k)
    total += term
assert total>1+b/a and 45041<=45247

def polynomial(d):
    x = d*a/4500
    return 510*x*x*(3-2*x)-1


lo,hi = Q(18813584,100000),Q(18813585,100000)
assert polynomial(lo)<0<polynomial(hi)
for _ in range(60):
    mid = (lo+hi)/2
    if polynomial(mid)<0:
        lo = mid
    else:
        hi = mid
d = float(hi)
rate = float(b)/3600
assert 180<d<190 and exp(rate*(4690-188.1))<1+b/a<exp(rate*(4700-d))
length = float(a/b)*expm1(rate*(d-188.1))*fsum(exp(rate*(10*k-d)) for k in range(19,470))
assert f'{length:.9f}'=='0.003589717'

for delay in (Q(0),Q(1,100),Q(1,20),Q(89,100),Q(10),Q(1001,97)):
    limit = Q(2047,100)
    assert index(limit,delay)<=ceil(10*limit)
    times = {Q(0),limit}
    for i in range(0,320):
        for offset in (-1,0,1):
            t = Q(i,10)-delay+Q(offset,10**12)
            if 0<=t<=limit:
                times.add(t)
    for t in times:
        j = index(t,delay)
        p = estimate(j,delay,limit)
        assert abs(p-t)<=Q(1,20)
        assert index(p,delay)==j
        assert ceil((t+delay)/10)==observation(j,delay)==ceil((p+delay)/10)
        for n in (0,1,100,200,int(t*10)):
            if n<=t*10:
                assert j-n==index(t-Q(n,10),delay)
print('Rational countdown boundaries, translations and capacity passed')
