"""Exact all-interval fit against an independent envelope of affine losses."""
from fractions import Fraction as F
from itertools import accumulate, combinations, product


def fit(r,b):
    intervals = [(sum(r[j:k]),sum(b[j:k])) for j,k in combinations(range(len(r)+1),2)]
    positive = [(x,y) for x,y in intervals if y>0]
    fixed = max((x for x,y in intervals if not y),default=0)
    pairs = max((F(abs(x*v-u*y),y+v) for (x,y),(u,v) in combinations(positive,2)),default=0)
    loss = F(max(fixed,pairs))
    scale = max([F(0)]+[(x-loss)/y for x,y in positive])
    return scale,loss


def width(r,b,a):
    prefixes = list(accumulate((x-a*y for x,y in zip(r,b,strict=True)),initial=0))
    return max(prefixes)-min(prefixes)


def envelope(r,b):
    # Follow every possible reset until the final return, adding both signs.
    lines = set()
    for j in range(len(r)):
        m = c = 0
        for k in range(j,len(r)):
            m -= b[k]
            c += r[k]
            lines.update(((m,c),(-m,-c)))
    points = {F(0)}
    for (m,c),(n,d) in combinations(lines,2):
        if m!=n:
            points.add(F(d-c,m-n))
    return min(max(m*a+c for m,c in lines) for a in points if a>=0)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    count = 0
    for n in range(1,4):
        for r,b in product(product(range(3),repeat=n),repeat=2):
            a,d = fit(r,b)
            assert a>=0 and d==width(r,b,a)==envelope(r,b)
            count += 1
    assert width((2,0,0,2),(1,1,1,1),1)==2
    assert fit((2,0,0,2),(1,1,1,1))==(F(2,3),F(4,3))
    assert envelope((2,0,0,2),(1,1,1,1))==F(4,3)
    print(count,'clock pairs and a zero-total-error control passed')
