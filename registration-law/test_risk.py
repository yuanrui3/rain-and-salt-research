"""Invented loss differences only. All integration is rational."""
from fractions import Fraction as Q

from risk import NODES, SIGNS, describe, summary, unrestricted, verdict


def grid(f):
    return {(x,y):f(x,y) for x,y in NODES}


def integrate(f):
    # Integrate each underlying analytic example directly.
    result = {}
    result['independent'] = sum(f(Q(s,2),Q(t,2)) for s,t in SIGNS)/4
    for name in ('opposite_magnitude','same_magnitude','same_signed','opposite_signed'):
        def g(s,t,u):
            if name.endswith('_signed'):
                t = s if name=='same_signed' else -s
            return f(s*u,t*(1-u if name=='opposite_magnitude' else u))
        result[name] = sum(g(s,t,Q(u,2))*w for s,t in SIGNS
                           for u,w in enumerate((1,4,1)))/24
    return result


def test():
    for f in (lambda x,y:Q(-3),lambda x,y:x-3*y+abs(x)+2*abs(y),
              lambda x,y:x*y,lambda x,y:abs(x*y),
              lambda x,y:3*x*abs(y)-7*y*abs(x)+4*x*y-2*abs(x*y)+x):
        assert summary(grid(f))==integrate(f)
    # Independently excite both asymmetric cross-terms, one at a time.
    for p,q in SIGNS:
        def tent(x,y):
            return max(0,p*x)*max(0,q*y)
        field = grid(tent)
        mu,m,radius2 = describe(field)
        assert m==(Q(p*q,4),Q(p,8),Q(q,8),Q(1,16))
        assert mu==Q(1,16) and radius2==Q(25,2304)
        assert summary(field)==integrate(tent)
    assert describe(grid(lambda x,y:x*y+(2*abs(x)-1)*(2*abs(y)-1)))[2]==Q(4,9)
    zero = grid(lambda x,y:0)
    assert unrestricted(zero,[0])=='tied'
    assert verdict([0,0])=='tied'
    for shift,want in [(Q(1,4),'reversal'),(Q(1,3),'touches_zero'),
                       (Q(3),'negative'),(Q(-1),'positive')]:
        values = summary(grid(lambda x,y:abs(x*y)-shift))
        assert verdict([values['same_magnitude'],values['opposite_magnitude']])==want
    xy = grid(lambda x,y:x*y)
    assert describe(xy)==(0,(1,0,0,0),Q(1,9))
    assert unrestricted(xy,summary(xy).values())=='reversal'
    assert unrestricted(grid(lambda x,y:x*y+Q(1,3)),[])=='excluded'
    mixed = grid(lambda x,y:x*(2*abs(y)-1)+Q(1,10))
    assert describe(mixed)==(Q(1,10),(0,1,0,0),Q(1,9))
    assert unrestricted(mixed,summary(mixed).values())=='unresolved'
    for bad in ({},{**xy,(0,0):0.5}):
        try:
            describe(bad)
        except ValueError:
            continue
        raise AssertionError('accepted a malformed field')
    try:
        unrestricted(xy,[Q(1,3)+Q(1,10**25)])
    except ArithmeticError:
        pass
    else:
        raise AssertionError('missed invalid witness')
    print('PASS rational quadrature, extrema, ties, witnesses and inconclusive bound')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
