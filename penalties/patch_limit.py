"""Nested subdivision of the product of per-call smoothstep minima."""
import numpy as np
from patch_taper import profile,nearest,smooth,WIDTHS

V = (3137+2*np.arange(64))/3200
D = (2*np.arange(65)[:,None]-2*np.arange(64)-1)/3200


def product(width,n):
    a = profile(V)
    z = np.where(D>=width,a,0.)
    for k in range(1,65):
        d = (2*k-1)/3200
        if d>=width:
            break
        j = np.arange(65-k)
        # Warming minima in reverse order, cooling minima in forward order.
        offsets = np.arange(min(n,int(np.ceil((width-d)*n/V.min()))))/n
        left = np.log(smooth((d+V[j,None]*offsets)/width)).sum(axis=1)
        right = np.log(smooth((d+2*offsets)/width)).sum()
        z[j+k,j] = a[j]*np.exp(left+right)
    return z


def report(width):
    limit = np.where(D>=width,profile(V),0.)
    intended = profile(V)*smooth(D/width)
    start = product(width,60)
    previous = start
    for power in range(15):
        n = 60<<power
        z = product(width,n)
        assert np.all(z<=previous+1e-10) and np.all(z>=limit-1e-10)
        assert abs(z+.5-np.round(z+.5)).min()>1e-9
        def diff(other):
            return abs(nearest(z)-nearest(other))
        x,y = diff(intended),diff(limit)
        yield (width,n,np.count_nonzero(diff(previous)),diff(start).max(),
               np.count_nonzero(x),x.max(),np.count_nonzero(y),y.max(),
               f'{abs(z-limit).max():.10f}')
        previous = z


if __name__=='__main__':
    for w in WIDTHS:
        for row in report(w):
            print(*row)
