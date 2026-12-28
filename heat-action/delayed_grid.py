"""Rational enclosures for delayed-pulse limits and fixed-grid collisions."""
from fractions import Fraction as F
from pathlib import Path


def exponential(x):
    assert 0<=x<1
    term = total = F(1)
    for i in range(1,40):
        term *= x/i
        total += term
    tail = term*x/40/(1-x/41)
    return total,total+tail


def smooth(x):
    t = min(F(1),x)
    return t*t*(3-2*t)


def symbol(a,d,u,extra):
    depth = a*u
    coverage = 255*smooth(depth/F(5,4))
    j = int(coverage+F(1,2))
    if abs(j-coverage)==F(1,2):
        return None
    factor = 255*F(17,20)*d*smooth(depth/F(8,5))
    lo,hi = [factor*(1-1/v) for v in exponential(F(23,100)*(u+extra))]
    k = int(lo+F(1,2))
    if not k-F(1,2)<lo<=hi<k+F(1,2):
        return None
    return (min(j,240),k) if j>10 and k else (0,0)


def check(report):
    raw = [line.split() for line in report.splitlines() if line.startswith('pulse limit')]
    assert len(raw)==3
    for m,row in zip((2,3,4),raw):
        a,b = F(1943+1100*m,8500),F(41652,104650)
        d = F(4,5)*smooth(F(m,3))
        age = 1/(15*a)
        lo,hi = [a*(v-1)/b for v in exponential(b*(F(1,2)-age))]
        assert 0<lo<hi<1
        for bits in (16,32):
            M = 2**bits-1
            i = int(M*lo)
            margin = min(M*lo-i,i+1-M*hi)
            assert margin>0
            print(-m,bits,i,'%.12f'%margin)
        misses = []
        for stamp in range(1800,7201,10):
            u = F(stamp-1800,3600)
            left,right = [symbol(a,d,u,v) for v in (age,F(0))]
            assert left is not None and right is not None
            if left!=right:
                misses.append(stamp)
        assert list(map(int,row[4:]))==[len(misses),misses[0],misses[-1],*left,*right]
        print('different',len(misses),'lower',(len(misses)+1)//2)


if __name__=='__main__':
    check(Path(__file__).with_name('delayed.txt').read_text())
