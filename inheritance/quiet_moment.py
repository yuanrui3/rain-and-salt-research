"""Temporal RMS under shared binary forcing with three persistence laws."""
from fractions import Fraction as F
from math import sqrt
import numpy as np
from quiet_spacing import rms
from quiet_storage import BITS

DEN = 2*8**16
LAWS = (1,4,7)


def histories(p):
    w = np.arange(2**17,dtype=np.int64)
    high = 1 if p==0 else 2**p
    x,y = np.zeros_like(w),np.full_like(w,high)
    flips = np.zeros_like(w)
    hits = [np.ones_like(w)]
    for j in range(17):
        g = (w>>j)&1
        if j:
            flips += g!=last
        last = g
        x,y = 3*x+g*high,3*y+g*high
        if p==0:
            high *= 4
        else:
            x = np.rint(x/4).astype(np.int64)
            y = np.rint(y/4).astype(np.int64)
        hits.append((2*x<high)&(2*y>=high))
    return np.stack(hits),flips


def moments(hits,flips,r):
    weights = np.array([r**(16-i)*(8-r)**i for i in range(17)],dtype=np.int64)[flips]
    assert weights.sum()==DEN
    c = hits.sum(axis=0)
    marg = [F(int(x),DEN) for x in hits@weights]
    first = F(int(c@weights),DEN)
    second = F(int((c*c)@weights),DEN)
    independent = first**2+sum(v*(1-v) for v in marg)
    assert sum(marg)==first
    return marg,first,second,independent


def report(check=None):
    full = rms(4)
    for p in (0,*BITS):
        h,f = histories(p)
        rows = [moments(h,f,r) for r in LAWS]
        if check:
            check(p,h,rows)
        for r,(_,mean,square,ind) in zip(LAWS,rows):
            scale = sqrt(square)/18
            vals = [mean,square,ind,scale,sqrt(ind)/18]
            if p in (0,12):
                vals.extend(scale*v for v in full)
            print(p,r,*(format(float(v),'.8g') for v in vals))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
