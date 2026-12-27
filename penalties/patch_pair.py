"""Continuous moduli and exact integer comparisons for an instantaneous record."""
import numpy as np


def limits(d,r):
    a,b = .5/d,.5/r
    w = 1.28*a
    cover = 255*(1.5*w-.5*w**3)
    # derivative divided by six equals a(1-a) + (b-2a)x - b x^2
    h = b-2*a
    x = min(1-a,(h+np.sqrt(h*h+4*b*a*(1-a)))/(2*b))
    def s(t):
        return t*t*(3-2*t)
    return cover,216.75*(s(x+a)-(1-b)*s(x)),216.75*(1.5*a+b)


def packed(i,j,d,r,upper):
    # i and j are half-grid indices. At an excluded upper limit round ties down.
    def cubic(k,n):
        k = np.minimum(k,n)
        return k*k*(3*n-2*k)
    def nearest(p,q):
        return (2*p+q-int(upper))//(2*q)
    c = nearest(255*cubic(i*32,50*d),(50*d)**3)
    f = nearest(867*cubic(i,2*d)*j,4*(2*d)**3*(2*r))
    return c,f


def measure(d,r):
    assert 63<=d<=1023 and 63<=r<=1023
    i = 2*np.arange(d+1,dtype=np.int64)[:,None]
    j = 2*np.arange(r+1,dtype=np.int64)[None,:]
    centre = packed(i,j,d,r,False)
    peaks = np.zeros(2,int)
    example = None
    for sign in (-1,1):
        u,v = np.clip(i+sign,0,2*d),np.clip(j+sign,0,2*r)
        bound = packed(u,v,d,r,sign>0)
        for k,(a,b) in enumerate(zip(centre,bound)):
            errors = (b-a)*sign
            assert errors.min()>=0
            peaks[k] = max(peaks[k],errors.max())
            if example is None and errors.max()>1:
                m,n = np.unravel_index(errors.argmax(),errors.shape)
                example = (m,n,sign,k,errors[m,n])
    return peaks,example


if __name__=='__main__':
    for p in range(6,11):
        for q in range(6,11):
            d,r = 2**p-1,2**q-1
            high,example = measure(d,r)
            print(p,q,*(f'{x:.10f}' for x in limits(d,r)),*high,*(example or ['-']))
