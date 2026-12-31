"""Small exact rational check of the manuscript's integration by parts."""
from fractions import Fraction as F
from math import factorial
from pathlib import Path
assert __debug__
def beta(m,n):
    return F(factorial(m)*factorial(n),factorial(m+n+1))
# Direct integrand versus its integrated form.
a=b=F(0)
for n in range(16):
    b += 12*F(-1,2)**n*beta(2,n+2)/factorial(n)
    k=n+1
    a += 48*F(-1,2)**k*(2*beta(2,k+1)-beta(1,k+1))/factorial(k)
    assert a==b
    if n==14:
        hi=b
assert 0<hi-b<F(3,10**18)
assert round(b,9)==round(hi,9)==F('0.312913446')
assert '0.312913446' in Path(__file__).with_name('Sensors.md').read_text()
print('PASS two exact integral expansions',float(b),float(hi))
