"""Algebraic checks for the half-day restart. No fit or numerical rollout."""
from fractions import Fraction as F
from math import factorial
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_clock import estimates
from check_noise import exponential


def check():
    assert __debug__
    # Exact half-day flow entries are enclosed by alternating exponentials.
    def partial(rate,n):
        return sum((-rate)**i/factorial(i) for i in range(n+1))
    a,b=F(1,4),F(1,70)
    low,high = (partial(a,13),partial(b,13)),(partial(a,12),partial(b,12))
    assert 0<low[0]<high[0]<low[1]<high[1]<1
    assert 1-high[0]-F(35,33)*(high[1]-low[0])>0
    # Positivity of the actual four time weights and their row sums.
    for component in range(3):
        entries=estimates(12,(0,4,8,12),component)
        assert all(w>e>=0 for w,e in entries)
        value=sum(w for w,e in entries)
        tol=sum(e for w,e in entries)
        s,t=(exponential([F(1)],rate)[0] for rate in (a,b))
        g=F(35,33)*(t-s)
        assert value==12*(s,g,1-s-g)[component] and tol<F(1,10**13)
    # On [-1,1] each factor is bounded by 1, 2 or 3 respectively.
    eta,delta=F('0.01'),F('0.08')
    assert eta+6*delta<F(1,2)
    def cubic(z):
        return z*(1-z)*(2*z-1)
    assert cubic(-1)==6 and all(cubic(z)==0 for z in (0,F(1,2),1))
    # Independent integration by parts: g = -1/2 d[z²(1-z)²]/dz.
    # Substitute s=1-z and bound the exponential by its Taylor series.
    center,err=exponential([F(0),F(1),F(-3),F(2)],a)
    def area(n):
        return a*sum((-a)**j/(factorial(j)*(j+3)*(j+4)*(j+5)) for j in range(n+1))
    lo,hi=area(13),area(12)
    assert 0<center-err<=lo<hi<=center+err
    error_floor=12*delta*lo
    assert error_floor > F('0.0035339')
    assert error_floor/(1+high[0]) > F('0.0019866')
    body=Path(__file__).with_name('Restart.md').read_text()
    assert all(t in body for t in ('0.0035339 mm','0.0019866 mm','16, 20 and 24'))
    print('Weighted excess lower bound (mm)',float(error_floor))
    print('Common excess lower bound (mm)',float(error_floor/(1+high[0])))
    print('PASS base flow, positive half-day weights and signed signal')


if __name__=='__main__':
    check()
