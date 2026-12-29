"""Enumerate vertices using integer units of 1/30 probability."""
from fractions import Fraction as F
from itertools import product
from delay import bounds,span

def vertices(mass,total):
    # At most one variable can be strictly between its endpoints.
    points=set()
    for free in range(len(mass)):
        for corner in product(*[(0,cap) for cap in mass]):
            x=list(corner)
            x[free]=total-sum(v for i,v in enumerate(x) if i!=free)
            if 0<=x[free]<=mass[free]:points.add(tuple(x))
    return points

def run():
    assert __debug__
    mass=(15,10,5)
    p=tuple(F(n,30) for n in mass)
    tables=list(product(((1,1),(1,-1),(-1,1),(-1,-1)),repeat=3))
    checked=0
    for total in (0,6,15,20,30):
        q=F(total,30)
        points=vertices(mass,total)
        for a,b in product(tables,repeat=2):
            def payoff(x):
                return sum((m-d)*(l[0]-r[0])+d*(l[1]-r[1])
                           for m,d,l,r in zip(mass,x,a,b))
            values=[payoff(x) for x in points]
            (lo,u),(hi,v)=bounds(p,q,a,b)
            assert lo*30==min(values) and hi*30==max(values)
            for end,alloc in ((lo,u),(hi,v)):
                x=tuple(30*t for t in alloc)
                assert x in points and payoff(x)==30*end
            assert 30*lo<=payoff([q*t for t in mass])<=30*hi
            assert span(p,q,b,a)==(-hi,-lo)
            assert span(p[::-1],q,a[::-1],b[::-1])==(lo,hi)
            checked+=1
    assert checked==20480
    for weights,q in ((p,None),(p,True),(p,F(-1)),(p,F(2)),(p[:-1],F(1)),((F(0),*p[1:]),F(0)),
                      ((None,*p[1:]),F(0)),((F(1),)*3,F(0))):
        try:bounds(weights,q,tables[0],tables[1])
        except ValueError:continue
        raise AssertionError('invalid mass')
    print('PASS',checked,'table pairs and delay masses, exact vertices and attaining allocations')
if __name__=='__main__':run()
