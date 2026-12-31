"""One scalar enclosure for the stated 23-coordinate error, without rollouts."""
from fractions import Fraction as F
from math import factorial
from pathlib import Path

def check():
    rho = F(19,20)
    # Alternating-series enclosure for exp(-1/48).
    def partial(n):
        return sum(F(-1,48)**i/factorial(i) for i in range(n+1))
    lo,hi = partial(7),partial(8)
    assert F(97,100)<lo<hi<1
    # Rate cap, separation of decoded knots and ordering of the last weights.
    assert F(297,5)*(1-lo)+2+2*rho < 10
    assert rho*(1-lo)/(2*lo)<F(11,1000)<2-2*rho
    assert 1-lo<lo
    lower = rho*(1-hi)*lo**22/2
    upper = rho*(1-lo)*hi**22/2
    assert 0<upper-lower<F(1,10**14)
    assert round(lower,6)==round(upper,6)==F(6193,1000000)
    assert '0.006193 mm' in Path(__file__).with_name('Width.md').read_text()
    print('PASS scalar error enclosure in mm',float(lower),float(upper))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
