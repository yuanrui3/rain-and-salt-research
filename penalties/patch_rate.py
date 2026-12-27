"""Riemann bounds for the deliberately repeated taper."""
import numpy as np
from patch_limit import V,D,profile,WIDTHS


def coefficients(w):
    i,j = np.where((D>0)&(D<w))
    t = D[i,j]/w
    integral = 3*(1-t)+2*t*np.log(t)-.5*(3-2*t)*np.log(3-2*t)
    slope = w*(1/V[j]+.5)*integral
    extra = -2*np.log(t*t*(3-2*t))
    cutoff = np.log(2*profile(V)[j])
    assert (slope>0).all()
    return i,j,slope,extra,cutoff


def direct(w,n,i,j):
    d = D[i,j]
    value = 0.
    for speed in (V[j],2.):
        count = min(n,int(np.ceil((w-d)*n/speed)))
        for start in range(0,count,32768):
            k = np.arange(start,min(start+32768,count))
            t = np.minimum(1.,(d+speed*k/n)/w)
            value -= np.log(t*t*(3-2*t)).sum()
    return value


def count(w,n,data):
    i,j,slope,extra,cutoff = data
    lower = n*slope
    upper = lower+extra
    unresolved = np.flatnonzero((lower<=cutoff)&(upper>cutoff))
    wrong = int((upper<=cutoff).sum())
    for k in unresolved:
        value = direct(w,n,i[k],j[k])
        assert lower[k]-1e-9<=value<=upper[k]+1e-9
        assert abs(value-cutoff[k])>1e-9
        wrong += int(value<=cutoff[k])
    return wrong,len(unresolved)


def summary(w):
    data = coefficients(w)
    i,j,slope,extra,cutoff = data
    out = []
    for ratio in ((cutoff-extra)/slope,cutoff/slope):
        k = np.argmax(ratio)
        assert abs(ratio[k]-np.rint(ratio[k]))>1e-5
        out.extend([int(np.floor(ratio[k]))+1,i[k],j[k]])
    n = 60
    last = None
    while True:
        bad,checks = count(w,n,data)
        if not bad:
            assert last is not None
            return [*out,*last,n,bad,checks]
        last = [n,bad,checks]
        n *= 2


if __name__=='__main__':
    for width in WIDTHS:
        print(width,*summary(width))
