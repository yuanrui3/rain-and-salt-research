"""Exact zero and adjacent floating starts at the last liquid step."""
from fractions import Fraction as F
from itertools import product
from math import inf,nextafter
import numpy as np
from test_frozen_product import codes,iterate
from liquid_product import liquid


def endpoint(start,b,n,tail):
    h,x = F(start),F(0)
    for dt in [F(1,2)]*n+([F(1,4)] if tail else []):
        h -= dt
        if h<0:
            x += (F(3,4)-x)*dt/2
        else:
            h /= 1+b*dt
            x = F(0)
    return h,x


def cases():
    for b,n,tail in product((F(1,2),F(1),F(2),F(4)),range(2,13),(0,900)):
        value = F(tail,3600)
        for _ in range(n):
            value = (1+b/2)*value+F(1,2)
        x = float(value)
        assert F(x)==value
        values = [nextafter(x,-inf),x,nextafter(x,inf)]
        seconds = n*1800+tail
        tests = liquid(np.array(values),np.full(3,seconds),np.full(3,-1.),np.full(3,float(b)))
        for side,start,end in zip((-1,0,1),values,tests,strict=True):
            exact = endpoint(start,b,n,tail)
            assert (exact[0]>0)-(exact[0]<0)==side
            old = iterate(start,0.,seconds,-1.,float(b),.75,.5)
            used = bool(end>0)
            actual = (float(end),0.) if used else old
            yield side,used,actual,exact,old


def report():
    totals = np.zeros((3,10),int)
    for side,used,actual,exact,old in cases():
        row = [1,used]
        for ref in (exact,old):
            row.extend((used and ref[0]<=0,not used and ref[0]>0,
                        actual[1]!=ref[1],codes(*actual)!=codes(*ref)))
        totals[side+1] += row
    for name,row in zip(('below','tie','above'),totals,strict=True):
        print(name,*row)


if __name__=='__main__':
    report()
