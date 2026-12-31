"""Exact checks of the noon observation and choice example. No fitted parameters."""
from fractions import Fraction as F
from math import factorial

half = F(1,2)


def magnitude(sign,z):
    return half+sign*2*z*(1-z)*(2*z-1)


def noon(sign,n):
    # w = 2z. The truncated Taylor polynomial of exp(-(1-w)/4)
    # is integrated against each of the four monomials of input.
    coefficients = (half,-sign,F(3*sign,2),F(-sign,2))
    start = F(378,5)
    for k in range(n+1):
        contribution = sum(c*F(factorial(j)*factorial(k),factorial(j+k+1))
                           for j,c in enumerate(coefficients))
        start += 12*F(-1,4)**k*(1+contribution)/factorial(k)
    return start


def check():
    assert __debug__
    # With z in [0,1], 2z(1-z) <= 1/2, so both rates are nonnegative.
    for sign in (1,-1):
        assert all(magnitude(sign,z)==half for z in (0,half,1))
        assert magnitude(sign,F(1,4))==half-sign*F(3,16)
        z = half
        assert 12*z-sign*24*z*z*(1-z)**2==6-sign*F(3,2)
    assert F(498,5)-F(27,2)*F(3,4)<90
    assert F(498,5)-12*F(4,5)+F(3,2)*F(3,4)>90
    low,high = [(noon(s,11),noon(s,12)) for s in (1,-1)]
    assert low[0]<low[1]<90<high[0]<high[1]
    for a,b in (low,high):
        assert b-a<F(1,10**12)
        assert round(a,6)==round(b,6)
        print('Noon storage (mm)',float(round(a,6)))
    # Columns are forecasts. Slot weights are fixed across the two columns.
    weights = (F(3,4),F(1,4))
    success = [(False,True),(True,False)]
    values = [sum(w*(2*y-1) for w,y in zip(weights,ys)) for ys in success]
    assert values==[-half,half]
    best = sum(max(0,v) for v in values)/2
    assert best==F(1,4)
    # Endpoint checks suffice for every fixed probability of taking the trip.
    assert all(sum(p*v for v in values)/2==0 for p in (0,1))
    print('PASS common sensors, storage bounds, equal-issue regret',best)


if __name__=='__main__':
    check()
