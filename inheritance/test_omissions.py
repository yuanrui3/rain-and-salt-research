"""Check the moment bounds by exhausting small subsets without reading any study rows."""
from fractions import Fraction as F
from itertools import combinations, product
from omissions import TAU, certificate, concentration, share, moments


def check(x,s):
    n = len(x)
    d = [abs(v)-abs(u) for v,u in zip(x,s,strict=True)]
    def mean(values):
        v = sum(values)/F(n)
        return v,v
    m,b = moments(mean(map(abs,x)),mean(map(abs,s)),mean(v*v for v in x),
                  mean(v*v for v in s),mean(2*v*u for v,u in zip(x,s)))
    assert m==sum(d)/n and b>=sum(v*v for v in d)/n
    k = certificate(n,m,b)
    assert (k==-1)==(m<=TAU)
    for size in range(1,n+1):
        worst = min(sum(a)/size for a in combinations(d,size))
        if n-size<=k:
            assert worst>TAU
        if k<n-1 and n-size==k+1 and b==sum(v*v for v in d)/n:
            # The certificate need not be sharp on this particular vector.
            assert worst<=m
    wins = [v for v in d if v>TAU]
    lost = sum(v< -TAU for v in d)
    w = len(wins)
    counts = lost,w,n-w-lost
    e = concentration(n,m,b,counts)
    if e is not None:
        assert 0<e<=sum(wins)**2/sum(v*v for v in wins)<=w
        for j in range(1,w+1):
            assert max(sum(t) for t in combinations(wins,j))/sum(wins)<=share(w,e,j)
    return k


def run():
    a = [F(-1),F(0),F(2)]
    for z in product(a,repeat=6):
        check(z[:3],z[3:])
    for z in product((-TAU*2,-TAU,F(0),TAU,2*TAU),repeat=4):
        check(tuple(max(x,0) for x in z),tuple(max(-x,0) for x in z))
    zero = (F(0),)*6
    assert check((F(1),)*6,zero)==5
    assert check((F(1),)+zero[:5],zero)==0
    assert check(zero,(F(1),)*6)==-1
    assert check((TAU,)*6,zero)==-1
    # Nonzero interactions, including cross terms with each repair.
    p,s,i = (F(4),F(-2),F(1)),(F(1),F(1),F(-1)),(F(-1),F(4),F(2))
    c = tuple(a+b+d for a,b,d in zip(p,s,i))
    check(c,s)
    assert sum(t*t for t in c)==sum(a*a+b*b+d*d+2*(a*b+a*d+b*d) for a,b,d in zip(p,s,i))
    assert sum(2*t*b for t,b in zip(c,s))==sum(2*a*b+2*b*b+2*b*d for a,b,d in zip(p,s,i))
    print('PASS 1354 exhaustive triples and margin arrays plus five controls')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
