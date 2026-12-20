"""Exact action timing examples. One tick is four weeks in the illustration."""
from fractions import Fraction as F


def validate(visits,clock,p):
    if (not isinstance(p,F) or not 0<p<1 or not visits or
            any(not isinstance(r,F) or not 0<r<=1 for r in clock) or
            any(type(t) is not int or t<0 or t>len(clock) for t in visits)
            or tuple(sorted(visits))!=tuple(visits)):
        raise ValueError('invalid visits, retention or pass strength')


def replay(visits,clock,p,power):
    # A pass damages a fraction 1-p of the remaining undamaged area.
    validate(visits,clock,p)
    loss = F(0)
    for t in range(len(clock)+1):
        if t:
            loss *= clock[t-1]**power
        for _ in range(visits.count(t)):
            loss += (1-loss)*(1-p)
    return loss


def moments(visits,clock,p):
    validate(visits,clock,p)
    suffix = [F(1)]
    for r in reversed(clock):
        suffix.append(suffix[-1]*r)
    n = len(visits)
    unit = 1-p**n
    weights = [(1-p)*p**(n-i-1)/unit for i in range(n)]
    z = [suffix[len(clock)-t] for t in visits]
    assert sum(weights)==1
    a,b = [sum(w*x**j for w,x in zip(weights,z,strict=True)) for j in (1,2)]
    variance = sum(w*(x-a)**2 for w,x in zip(weights,z,strict=True))
    assert variance==b-a*a
    assert (variance==0)==(len(set(z))==1)
    return unit,a,b


def error_bounds(a,b):
    # Enclose the minimax error for normalized losses by exact bisection.
    if not 0<=a*a<=b<=a<=1:
        raise ValueError('infeasible moments')
    if a*a==b:
        return F(0),F(0)
    lo,hi = a,F(1)
    for _ in range(80):
        mid = (lo+hi)/2
        if mid*(1+mid)<a+b:
            lo = mid
        else:
            hi = mid
    assert lo*(1+lo)<=a+b<=hi*(1+hi)
    return lo-a,hi-a


def example():
    p = F(1,2)
    clock = (p,)*4
    for name,v in [('first',(0,)*5),('spaced',tuple(range(5))),('last',(4,)*5)]:
        unit,a,b = moments(v,clock,p)
        raw = [replay(v,clock,p,j) for j in (1,2)]
        assert raw==[unit*a,unit*b]
        print(name,*raw,'normalized',a,b,'gap',b-a*a)
        if name=='spaced':
            low,high = error_bounds(a,b)
            assert high-low<=F(1,2**80)
            print('normalized_minimax_floor_ceiling_1e-9',
                  low*10**9//1,-((-high*10**9)//1))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    example()
