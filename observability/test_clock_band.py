"""Compare shared-clock extrema with independent expansion onto short ticks."""
from collections import defaultdict
from dataclasses import replace
from fractions import Fraction as Q
from random import Random

from clock_band import bounds
from sampling import Match, Reading, Tap


def sample(*taps):
    return Reading('run','site-grid','clock','radiance',tuple(taps))


def record(i,a,b,c):
    return Match(str(i),'family','fit',a,(('A',b),('B',c)))


def expand(reading,delay):
    # Integer sixths of a tick. Points never overlap uniform bins.
    x = defaultdict(Q)
    total = sum(t.weight for t in reading.taps)
    for t in reading.taps:
        a,b = t.start*6+delay,t.stop*6+delay
        if a==b:
            x[t.site,a,'point']+=Q(t.weight,total)
        else:
            for j in range(a,b):
                x[t.site,j,'bin']+=Q(t.weight,total*(b-a))
    assert sum(x.values())==1
    return x


def oracle(batch):
    series = defaultdict(dict)
    for s in range(-12,13):
        errors = []
        for m in batch:
            x = expand(m.reference,0)
            for method,p in m.predictions:
                y = expand(p,s)
                error = 1-sum(min(x[k],y[k]) for k in x.keys() & y.keys())
                series[m.source_id,method][s] = error
                errors.append(error)
        series[None][s] = sum(errors)/len(errors)
    found = bounds(batch,-2,2)
    assert found.keys()==series.keys()
    for key,f in series.items():
        # Each integer tick can be a discontinuity. Inside one tick,
        # finite differences on the five inner samples must be constant.
        limits = []
        for j in range(-12,12,6):
            y = [f[j+i] for i in range(1,6)]
            step = y[1]-y[0]
            assert all(z==y[0]+i*step for i,z in enumerate(y))
            limits.extend([y[0]-step,y[-1]+step])
        r = found[key]
        assert r.minimum==min(f.values())==f[r.minimum_at*6]
        assert r.supremum==max([*f.values(),*limits])
        if r.maximum_at is None:
            assert r.supremum>max(f.values())
        else:
            assert r.supremum==f[r.maximum_at*6]


def test():
    point = lambda t: Tap('x',t,t,1)
    row = record(0,sample(point(0)),sample(point(-1)),sample(point(1)))
    result = bounds([row],-1,1)
    assert result['0','A'].minimum==result['0','B'].minimum==0
    assert result[None].minimum==Q(1,2) and result[None].supremum==1
    assert bounds([row],0,0)[None].minimum==1
    # Nominal agreement, possible alignment, and robust agreement differ.
    fixed = sample(point(0))
    exact = record(1,fixed,fixed,fixed)
    assert bounds([exact],0,0)[None].supremum==0
    uncertain = bounds([exact],-1,1)[None]
    assert uncertain.minimum==0 and uncertain.supremum==1
    # A constant delay aligns the whole exposure only at the upper limit.
    first = sample(Tap('x',0,2,2))
    second = sample(Tap('x',-1,0,1),Tap('x',0,1,1))
    shifted = bounds([record(2,first,second,second)],0,1)[None]
    assert shifted.minimum==0 and shifted.minimum_at==1
    assert shifted.supremum==Q(1,2) and shifted.maximum_at==0
    a = sample(point(0),Tap('x',0,2,1))
    b = sample(point(0),Tap('x',-2,0,1))
    r = bounds([record(1,a,b,b)],0,2)[None]
    assert r.minimum==Q(1,2) and r.supremum==1 and r.maximum_at is None
    other = replace(a,clock='other')
    for bad in (([],0,1),([row],True,2),([row],1,0),([row,row],0,2),
                ([row,record(1,other,other,other)],0,1)):
        try:
            bounds(*bad)
        except ValueError:
            continue
        raise AssertionError('accepted invalid clock, acquisition or manifest')
    rng = Random(76084)
    choices = [(site,l,r) for site in ('x','y') for l in range(4)
               for r in range(l,4)]
    def draw():
        return sample(*(Tap(*key,rng.randint(1,4)) for key in
                        rng.sample(choices,rng.randint(1,3))))
    for _ in range(60):
        oracle([record(i,draw(),draw(),draw()) for i in range(2)])


if __name__=='__main__':
    test()
    print('PASS shared delay, unattained supremum and 60 expanded clocks')
