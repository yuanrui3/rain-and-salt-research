"""Artificial cooling rates and observation times, with decimal inversion."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as Q
from enclose import isolate,partition,heat_intervals


def dec(q):
    return D(q.numerator)/D(q.denominator)


def test(a,b,d):
    limit,roots = isolate(a,b,d)
    end = (1+dec(b)/dec(a)).ln()*3600/dec(b)
    assert dec(limit[0])<=end<=dec(limit[1])
    def ramp(t):
        t = min(D(1),t)
        return (3-2*t)*t*t
    def values(t):
        hours = t/3600
        x = dec(a)*hours
        return (255*ramp(x/D('1.25')),
                255*D('.85')*dec(d)*(1-(-D('.23')*hours).exp())*ramp(x/D('1.6')))
    for c,row in enumerate(roots):
        assert len(row)==int(values(D(7200))[c]+D('.5'))
        for j,(l,h) in enumerate(row):
            assert 0<=h-l<=Q(1,10**25)
            assert values(dec(l))[c]<=j+D('.5')<=values(dec(h))[c]
    times = [0,513,1713,6341,7199]
    groups = partition(limit,roots,times)
    assert len(groups)>0
    for (l,h,events),(low,high) in zip(groups,heat_intervals(a,b,times,roots,groups),strict=True):
        for t in (l,h):
            H = dec(a)/dec(b)*((dec(b)*dec(t)/3600).exp()-1)
            assert dec(low)<=H<=dec(high)
    return len(groups)


with localcontext() as ctx:
    ctx.prec = 85
    print(test(Q(5,8),Q(1,3),Q(0)),test(Q(9,10),Q(1,4),Q(1,2)),
          'invented heat cut bounds verified')
