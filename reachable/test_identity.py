"""Exact synthetic checks of the two-step identity and freeze transition."""
from fractions import Fraction as F
from itertools import product


def advance_heat(h,a,b,dt,n):
    # Direct iteration with the sign decision made before damping.
    for _ in range(n):
        h += a*dt
        if h>0:
            h /= 1+b*dt
    return h


def geometric(h,a,b,dt,n):
    """First nonpositive step is linear, even if it overshoots zero."""
    assert a<=0 and b>0 and dt>0 and n>=0
    if h<=0:
        return h+a*dt*n
    def liquid(k):
        return a/b+(h-a/b)/(1+b*dt)**k
    if liquid(n)>0:
        return liquid(n)
    lo,hi = 0,n
    while hi-lo>1:
        k = (lo+hi)//2
        if liquid(k)>0:
            lo = k
        else:
            hi = k
    assert liquid(lo)>0 and liquid(lo)+a*dt<=0
    return liquid(lo)+a*dt*(n-lo)


def smooth(t):
    u = max(F(0),min(t,F(1)))
    return u*u*(3-2*u)


def frost(p,r):
    return F(17,20)*r*smooth(p*F(5,8))


def end(r,d,k,total,split):
    for step in (split,total-split):
        assert 0<k*step<1
        r += k*step*(d-r)
    return r


def identity(p,q,r,d,k,total,u,v):
    a,b = end(r,d,k,total,u),end(r,d,k,total,v)
    shift = (r-d)*k*k*(v*(total-v)-u*(total-u))
    assert b-a==shift
    observed = (frost(p,b)-frost(q,b))-(frost(p,a)-frost(q,a))
    expected = F(17,20)*shift*(smooth(p/F(8,5))-smooth(q/F(8,5)))
    assert observed==expected
    if u+v==total or d==r or u==v:
        assert shift==0
    return shift,observed


def test():
    count = 0
    # Include a step exactly landing on zero, overshoots and no crossing.
    for h,a,b,dt,n in product((-1,0,1,2),(0,-1,-3),(1,2),(1,2,4),range(11)):
        args = F(h),F(a),F(b),F(1,dt),n
        assert geometric(*args)==advance_heat(*args)
        count += 1
    checks = 0
    for i,j,r,d,k,u,v in product((0,1,4,5),(0,1,4,5),(0,1,2),(0,1,2),(1,2),(1,2,3),(1,2,3)):
        p,q = F(i,2),F(j,2)
        dr,df = identity(p,q,F(r,2),F(d,2),F(k,3),F(1),F(u,4),F(v,4))
        assert (df==0)==(dr==0 or i==j or min(i,j)>=4)
        checks += 1
    print('PASS',count,'heat cases and',checks,'frost identities')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
