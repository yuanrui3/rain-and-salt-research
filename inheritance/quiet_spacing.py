"""Spacing between frost disagreements and a four-reading material average."""
from fractions import Fraction as F
import numpy as np
from quiet_shade import fs


def displacements():
    values = {F(0)}
    for k in range(1,13):
        values = {3*x/4+d for x in values for d in (F(-1,8),F(1,8))}
        yield min(map(abs,values))*(2*4**k)


def histories():
    # Center both values at the cut and scale by 2*4**n.
    paths = [(-1,1)]
    for n in range(1,18):
        span = 2*3**n
        offset = 4**(n-1)
        paths = [(v,bits | (int(v<0<=v+span)<<n))
                 for x,bits in paths for v in (3*x-offset,3*x+offset)]
    return {bits for _,bits in paths}


def bound(k):
    n = 0
    while 2*3**(n+k)>4**n:
        n += 1
    return n


def rms(count):
    a = fs.surface.material(np.array([108.,109.])/255,np.ones(2),'neural')
    delta = (a[1]-a[0])*count/4
    return np.sqrt(np.mean(delta[:,3]**2)),np.sqrt(np.mean(np.sum(delta[:,:3]**2,axis=1)))


def report():
    masks = histories()
    maxima = [max(((m>>n)&15).bit_count() for m in masks) for n in range(15)]
    print('minimum',*displacements())
    print('exclusion',*(bound(k) for k in (1,2,3)))
    print('maximum',*maxima)
    print('late masks',*sorted({m>>14 for m in masks}))
    for label,count in [('endpoints',maxima[-1]),('continuous',4)]:
        print(label,*(format(x,'.9g') for x in rms(count)))


if __name__=='__main__':
    report()
