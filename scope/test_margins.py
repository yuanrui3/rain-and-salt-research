"""Sharp bounds for balanced four-image residuals. No simulation data."""
from fractions import Fraction as F
from itertools import product
from math import isclose,isfinite,sqrt


def bounds(q,h,s):
    if not all(isfinite(x) for x in (q,h,s)):
        raise ValueError('need finite mean squares')
    low,high = max(0,4*h+4*s-16*q),4*min(h,s)
    if min(q,h,s)<0 or high<low:
        raise ValueError('inconsistent mean squares')
    return low,high


def audit(rows):
    a,b,c,d = rows
    n = len(a)
    assert n>0 and all(len(row)==n for row in rows)
    def dot(u,v):
        return sum(x*y for x,y in zip(u,v,strict=True))/n
    def diff(u,v):
        return tuple(x-y for x,y in zip(u,v,strict=True))
    def ms(u):
        return dot(u,u)
    h1,h2 = diff(a,b),diff(c,d)
    q = [ms(row) for row in rows]
    h = [ms(h1),ms(h2)]
    s = [ms(diff(c,a)),ms(diff(d,b))]
    interaction = ms(diff(h2,h1))
    return q,h,s,interaction,sum(h)-2*dot(h1,h2)


def small_effect():
    # Both contrasts are exactly representable in binary64.
    gap = 2.**-29
    a,b,c,d = .75,.5,.75+gap,.5
    first,last = a-b,c-d
    direct = (last-first)**2
    indirect = first*first+last*last-2*first*last
    exact = F(last)**2+F(first)**2-2*F(first)*F(last)
    assert direct==exact==F(1,2**58) and indirect==0


def test():
    small_effect()
    for args in ((-1,0,0),(1,-1,0),(1,0,-1),(1,float('nan'),1),(float('inf'),0,0)):
        try:
            bounds(*args)
        except ValueError:
            continue
        raise AssertionError('accepted invalid input')
    a,b,c,d = [(F(i,10),F(j,10)) for i,j in ((1,-1),(-1,-1),(1,1),(-1,1))]
    for rows,truth in (((a,b,c,d),0),((a,c,c,a),F(8,100))):
        q,h,s,value,product_form = audit(rows)
        assert q==[F(1,100)]*4 and h==s==[F(2,100)]*2
        assert bounds(q[0],h[0],s[0])==(0,F(8,100))
        assert value==product_form==truth
    # Direct channel arithmetic on all 3^8 two-channel patterns.
    for values in product((F(-1),F(0),F(1)),repeat=8):
        q,h,s,v,w = audit([values[i:i+2] for i in (0,2,4,6)])
        low,high = bounds(sum(q)/4,sum(h)/2,sum(s)/2)
        assert low<=v==w<=high
    # For every feasible triple below check endpoints and midpoint,
    # holding each image and each one-factor error individually fixed.
    count = 0
    for q,h,s in product(range(5),range(17),range(17)):
        if max(h,s)>4*q:
            try:
                bounds(q,h,s)
            except ValueError:
                continue
            raise AssertionError('accepted inconsistent triple')
        lo,hi = bounds(q,h,s)
        for v in (lo,(lo+hi)/2,hi):
            i = v/16
            magnitudes = [q-(h+s)/4+i,h/4-i,s/4-i,i]
            rows = [[2*sqrt(m)*sign for m,sign in zip(magnitudes,(1,x,y,x*y))]
                    for y,x in product((-1,1),(1,-1))]
            qs,hs,ss,val,via_product = audit(rows)
            for obs,want in zip(qs+hs+ss+[val,via_product],[q]*4+[h]*2+[s]*2+[v]*2,strict=True):
                assert isclose(obs,want,abs_tol=1e-12,rel_tol=0)
            count+=1
    assert count==3*sum((4*q+1)**2 for q in range(5))
    print('PASS 6561 exact fields and',count,'balanced constructions')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    test()
