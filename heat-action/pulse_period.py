"""Period of the excess numerator and a finite check of permanent accuracy."""
from fractions import Fraction as F
from math import isqrt
import numpy as np
from pulse_clock import design


def excess(b,k):
    r = b%(2*k)
    d = min(r,2*k-r)
    return k if d==k else d*(k-d)


def error(b,k):
    return F(351*(b*b+excess(b,k)),4*k*b*b)


def ordered(b,k):
    # Distinct centers, direct recurrence over every earlier center.
    assert 1<=k<=b+1
    i = np.arange(b+1,dtype=np.int64)
    costs = 2*i**2
    dist = i[None,:]-i[:,None]
    step = np.where(dist>0,dist**2,10**12)
    for _ in range(k-1):
        costs = np.min(costs[:,None]+step,axis=0)
    total = int(np.min(costs+2*(b-i)**2))
    return F(total*351,4*b*b)


def check():
    for k in range(1,129):
        column = [excess(i,k) for i in range(2*k)]
        assert max(column)==max(k,k*k//4) and column.count(0)==1
    for k in range(1,33):
        for b in range(1,97):
            assert error(b,k)==design(b,k)[1]
    k = 88
    limit = isqrt(351*max(k,k*k//4)-1)+1
    values = {b:error(b,k) for b in range(1,limit+1)}
    for b,v in values.items():
        assert v==design(b,k)[1]
    first = min(b for b in values if values[b]<=1)
    misses = [b for b in values if b>first and values[b]>1]
    final = max(misses)
    worst = max(misses,key=values.get)
    assert values[limit]<=1 and final<limit and first==175
    print('sufficient',limit,'first',first,'permanent',final+1)
    print('later failures',len(misses),'worst',worst,values[worst])
    for b in (first,first+1,256,final,final+1):
        assert values[b]==ordered(b,k)
        print(b,values[b],'excess',excess(b,k))


if __name__=='__main__':
    check()
