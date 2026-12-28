"""Average timestamp errors on the certified two-trajectory domain."""
from fractions import Fraction as F
from pathlib import Path


def continuous(k):
    return F(351,4*k)


def discrete(n,k):
    a,b = divmod(n+1,k)
    loss = (k-b)*(a*a//4)+b*((a+1)**2//4)
    return F(351*loss,n*(n+1))


def groups(n):
    if n==1:
        yield ((0,),)
        return
    for parts in groups(n-1):
        yield parts+((n-1,),)
        for i,g in enumerate(parts):
            yield parts[:i]+(g+(n-1,),)+parts[i+1:]


def votes(g,n):
    mistakes = 0
    for j in range(1,n+1):
        warm = sum(i>=j for i in g)
        mistakes += min(warm,len(g)-warm)
    return mistakes


def verify(n):
    best = {}
    for parts in groups(n+1):
        k = len(parts)
        loss = sum(votes(g,n) for g in parts)
        best[k] = min(best.get(k,loss),loss)
    dp = {0:0}
    for k in range(1,n+2):
        dp = {end:min(val+votes(range(i,end),n) for i,val in dp.items() if i<end)
              for end in range(k,n+2)}
        assert dp[n+1]==best[k]
        assert F(351*best[k],n*(n+1))==discrete(n,k)


def integrate(k):
    area = F(0)
    for i in range(k):
        a,b = F(i,k),F(i+1,k)
        mid = (a+b)/2
        area += (mid**2-a**2)/2-a*(mid-a)
        area += b*(b-mid)-(b**2-mid**2)/2
    assert area*351==continuous(k)


def report():
    assert 'common prediction errors 175 176' in Path(__file__).with_name('pulse-menu.txt').read_text().splitlines()
    for n in range(1,8):
        verify(n)
    print('unrestricted and interval checks',sum(n+1 for n in range(1,8)))
    n = 2000
    for k in (1,2,16,256,512,1024,2000,2001):
        integrate(k)
        print('messages',k,'continuous',continuous(k),'menu',discrete(n,k))
    for k in range(1,n+2):
        assert abs(discrete(n,k)-continuous(k))<=F(351,4*k*n)+F(351*k,4*n*(n+1))
    print('at most one',min(k for k in range(1,n+2) if continuous(k)<=1),
          min(k for k in range(1,n+2) if discrete(n,k)<=1))


if __name__=='__main__':
    report()
