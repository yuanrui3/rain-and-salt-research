"""Compare pooled RMS with enclosure uncertainty. Bounds exclude arithmetic roundoff."""
from fractions import Fraction as Q
from math import isfinite,nextafter,sqrt,inf,fsum


# Compare computed binary inputs against the exact decimal threshold.
# Rounding the difference first can erase a strict inequality.
TOL = Q(1,10**12)


def interval(mse,uncertainty,normal):
    if not (isfinite(mse) and mse>=0 and 0<=uncertainty<1):
        raise ValueError('Invalid loss or enclosure width')
    # Conservative even if every changed site attains the maximal range.
    error = nextafter((4 if normal else 1)*float(uncertainty),inf)
    low = max(0.,nextafter(mse-error,-inf))
    high = nextafter(mse+error,inf)
    return max(0.,nextafter(sqrt(low),-inf)),nextafter(sqrt(high),inf)


def strict(reference,candidate,tol=TOL):
    a,b = reference
    x,y = candidate
    if not 0<=a<=b or not 0<=x<=y:
        raise ValueError('Reversed loss interval')
    if Q(a)-Q(y)>tol:
        return 'yes'
    if Q(b)-Q(x)<=tol:
        return 'no'
    return 'unresolved'


def pooled(branches):
    assert len(branches)==3
    return max(v for v,e in branches),fsum(e for v,e in branches)/3


def verdict(loss,peak,cap,payload,midpoint,physical):
    if payload>245780 or Q(peak)-Q(cap)>TOL:
        return 'no','no'
    main = strict(midpoint,loss)
    second = strict(physical,loss)
    if 'no' in (main,second):
        return main,'no'
    if 'unresolved' in (main,second):
        return main,'unresolved'
    return main,second


def smallest(decisions):
    for width in (1,4,8):
        if decisions[width]=='yes':
            return str(width)
        if decisions[width]=='unresolved':
            return 'unresolved'
        assert decisions[width]=='no'
    return 'none'
