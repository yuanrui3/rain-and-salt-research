"""Exact possible split times under a shared interval of frost goals."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import floor

Q, TOP = F(3,4), F(867,4)


def code(v):
    return floor(v+F(1,2))


def side(x,g,t,below):
    """Inclusive time window for x_n < t (or x_n >= t). None means no end."""
    initial = (x<t)==below
    if g==t or initial==((g<t)==below):
        return (0,None) if initial else (0,-1)
    lo,hi = 0,1
    def unchanged(n):
        return ((g+(x-g)*Q**n<t)==below)==initial
    while unchanged(hi):
        lo,hi = hi,hi*2
    while hi-lo>1:
        mid = (hi+lo)//2
        if unchanged(mid):
            lo = mid
        else:
            hi = mid
    return (0,lo) if initial else (hi,None)


def windows(x,y,a,b):
    """Return one possibly overlapping inclusive interval per reachable cut."""
    if any(type(v) not in (int,F) for v in (x,y,a,b)) or not (0<=x<=y<=TOP and 0<=a<=b<=TOP):
        raise ValueError('ordered rational values in code units required')
    if x==y:
        return []
    result = []
    for j in range(code(min(x,a)),code(max(y,b))):
        t = j+F(1,2)
        i,l = side(x,a,t,True)
        k,r = side(y,b,t,False)
        start = max(i,k)
        end = min((v for v in (l,r) if v is not None),default=None)
        if end is None or start<=end:
            result.append((start,end,t))
    return result


def witness(y,a,t,n):
    if n==0:
        return a
    return max(a,(t-Q**n*y)/(1-Q**n))


def grid():
    pairs = list(combinations_with_replacement([F(217,2)+F(j,4) for j in range(-4,5)],2))
    for (x,y),(a,b) in product(pairs,repeat=2):
        yield x,y,a,b


def report():
    all_cases,agree = [0]*3,[0]*3
    safe = hull = 0
    for x,y,a,b in grid():
        w = windows(x,y,a,b)
        group = 0 if not w else 2 if any(r is None for _,r,_ in w) else 1
        all_cases[group] += 1
        if code(x)==code(y):
            agree[group] += 1
            if a==b and not w:
                safe += 1
                hull += int(code(min(x,a))!=code(max(y,a)))
    print('all',*all_cases)
    print('agree',*agree)
    print('constant safe',safe,'spanning hull',hull)


if __name__=='__main__':
    report()
