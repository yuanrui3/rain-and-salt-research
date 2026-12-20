"""Check accumulated weight differences by independently pairing time quantiles."""
from dataclasses import replace
from fractions import Fraction as Q
from random import Random

from exposure_rate import rate_distance, target_band, loss_gap
from sampling import Reading, Tap, distance


def sample(*taps):
    return Reading('capture','patch','tick','signal',tuple(Tap(*t) for t in taps))


def quantiles(reading,site):
    """Expand uniform exposures to unit bins, interleaving point masses."""
    taps = [t for t in reading.taps if t.site==site]
    total = sum(t.weight for t in reading.taps)
    pieces = []
    u = Q(0)
    for i in range(min(t.start for t in taps),max(t.stop for t in taps)+1):
        point = sum(Q(t.weight,total) for t in taps if t.start==t.stop==i)
        interval = sum(Q(t.weight,total*(t.stop-t.start)) for t in taps
                       if t.start<=i<t.stop)
        for mass,width in ((point,0),(interval,1)):
            if mass:
                pieces.append((u,u+mass,Q(i),width/mass))
                u += mass
    return pieces


def oracle(a,b,rates,shift):
    area = Q(0)
    for site,rate in rates.items():
        left,right = quantiles(a,site),quantiles(b,site)
        assert left[-1][1]==right[-1][1]
        for l,h,x,s in left:
            for p,q,y,t in right:
                u,v = max(l,p),min(h,q)
                if u>=v:
                    continue
                # Time difference between observations of the same cumulative mass.
                def gap(f):
                    return x+s*(f-l)-y-t*(f-p)-shift
                parts = [u,v]
                if t!=s:
                    root = u-gap(u)/(s-t)
                    if u<root<v:
                        parts.insert(1,root)
                for m,n in zip(parts,parts[1:]):
                    area += rate*(n-m)*abs(gap((m+n)/2))
    return area


def test():
    a = sample(('x',-2,2,1))
    b = sample(('x',0,0,1))
    r = {'x':Q(1,10)}
    assert distance(a,b)==1
    assert rate_distance(a,b,r)==Q(1,10)
    assert rate_distance(a,b,r,1)==Q(1,8)
    assert rate_distance(a,b,r,3)==Q(3,10)
    assert rate_distance(a,b,{'x':0})==0
    assert target_band(a,b,r,(5,5),(-1,1))==(Q(39,8),Q(41,8))
    assert loss_gap(5,6,(Q(39,8),Q(41,8)))==(-1,Q(-3,4))
    assert loss_gap(5,6,(4,7))==(-1,1)
    assert loss_gap(6,5,(4,5))==(1,1)
    # Check the shared-target decision with all kinks and interval ends.
    for x in range(-3,4):
        for y in range(-3,4):
            for l,h in ((-1,1),(0,0),(-2,3),(3,4)):
                vals = [abs(x-t)-abs(y-t) for t in range(l,h+1)]
                assert loss_gap(x,y,(l,h))==(min(vals),max(vals))
    for bad in (((1,0),(0,1)),((2,3),(1,0)),((1,1),(0,0.5))):
        try:
            target_band(a,b,r,*bad)
        except ValueError:
            continue
        raise AssertionError('invalid interval accepted')
    c = sample(('x',-2,0,1),('x',0,2,1))
    assert rate_distance(a,c,r)==0
    # Opposite shifts require a single common clock even at distinct sites.
    p = sample(('x',0,0,1),('y',0,0,1))
    q = sample(('x',1,1,1),('y',-1,-1,1))
    assert target_band(p,q,{'x':1,'y':1},(3,3),(-1,1))==(2,4)
    for bad in ((a,b,{}),(a,b,{'x':-1}),(a,b,{'x':True}),(a,b,{'x':.1}),
                (a,replace(b,quantity='other'),r),(a,q,{'x':0,'y':0})):
        try:
            rate_distance(*bad)
        except ValueError:
            continue
        raise AssertionError('unbounded or invalid case passed')
    rng = Random(92006)
    choices = [(i,j) for i in range(-2,3) for j in range(i,4)]
    for _ in range(60):
        rates = {s:Q(rng.randint(1,5),7) for s in ('x','y')}
        def draw():
            return sample(*[(s,i,j,k) for s in rates for (i,j),k in
                             zip(rng.sample(choices,3),(1,2,3),strict=True)])
        a,b = draw(),draw()
        grid = [Q(i,3) for i in range(-3,5)]
        values = [oracle(a,b,rates,t) for t in grid]
        assert [rate_distance(a,b,rates,t) for t in grid]==values
        assert all(rate_distance(b,a,rates,-t)==v for t,v in zip(grid,values))
        assert max(values)==max(values[0],values[-1])
        assert target_band(a,b,rates,(0,1),(grid[0],grid[-1]))==(
            -max(values),1+max(values))
        assert all(2*v<=u+w for u,v,w in zip(values,values[1:],values[2:]))


if __name__=='__main__':
    test()
    print('PASS finite exposures, paired absolute loss and 480 quantile checks')
