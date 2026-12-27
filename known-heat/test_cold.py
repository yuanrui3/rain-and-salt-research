"""Independent clipping of affine warmer-branch paths on invented inputs."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from random import Random
import sys
from cold import cold_record,identify
from witnesses import certificate

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'heat-gap'))
from past import smooth


def restrict(domain,slope,offset,lower,upper):
    # Intersect with lower <= slope * initial_gap + offset <= upper.
    a,b = domain
    if slope==0:
        if (lower is not None and offset<lower) or (upper is not None and offset>upper):
            return None
    else:
        assert slope>0
        if lower is not None:
            a = max(a,(lower-offset)/slope)
        if upper is not None:
            b = min(b,(upper-offset)/slope)
    return (a,b) if a<=b else None


def oracle(heat,initial,steps):
    # One segment stores the initial domain, and affine warmer heat as
    # a function of initial gap. Derive the observation on each side.
    h = F(heat)
    segments = [(tuple(map(F,initial)),F(1),h)]
    for factor,pulse,obs in steps:
        c = F(factor)
        t = h+F(pulse)
        h = min(t,t/(1+c))
        q = max(F(0),-h)
        new = []
        for (a,b),m,z in segments:
            u = z+F(pulse)
            root = -u/m
            for left,right,liquid in [(a,min(b,root),False),(max(a,root),b,True)]:
                if left>right or (liquid and left==right==root):
                    continue
                r,s = (m/(1+c),u/(1+c)) if liquid else (m,u)
                bounds = (left,right)
                if obs is not None:
                    slope,offset = (F(0),q) if liquid else (r,q+s)
                    bounds = restrict(bounds,slope,offset,*obs)
                if bounds is not None:
                    new.append((bounds,r,s))
        segments = new
    if not segments:
        return None
    domains = sorted(x[0] for x in segments)
    assert all(right==left for (_,right),(left,_) in zip(domains,domains[1:]))
    return domains[0][0],domains[-1][1]


def replay(h,d,steps):
    x,y = F(h),F(h)+F(d)
    result = [y-x]
    for c,u,obs in steps:
        x,y = [min(v+F(u),(v+F(u))/(1+F(c))) for v in (x,y)]
        assert x<=y
        value = max(-x,0)-max(-y,0)
        assert obs is None or obs[0]<=value<=obs[1]
        result.append(y-x)
    return result


def check(h,initial,steps):
    record = cold_record(h,steps)
    answer = identify(initial,record)
    exact = oracle(h,initial,steps)
    ids = certificate(initial,record)
    assert len(ids)<=2
    subset = [(c,u,obs if j in ids else None) for j,(c,u,obs) in enumerate(steps)]
    assert oracle(h,initial,subset)==exact
    assert (answer is None)==(exact is None)
    if answer is None:
        return False,False
    assert answer[0]==exact
    for p in (F(0),F(1,3),F(1)):
        start = exact[0]+p*(exact[1]-exact[0])
        for d,(low,high) in zip(replay(h,start,steps),answer,strict=True):
            assert low<=d<=high
            if p==0:
                assert low==d
            if p==1:
                assert high==d
    relaxed = smooth(initial,[(c,obs) for c,_,obs in steps])
    assert relaxed is not None
    for (a,b),(x,y) in zip(answer,relaxed,strict=True):
        assert x<=a<=b<=y
    return True,answer!=relaxed


def run():
    results = []
    options = [None,(-1,-1),(0,0),(0,1),(1,1),(1,2)]
    for h,u,v,a,b in product((-1,0,1),(-1,0,1),(-1,0,1),options,options):
        results.append(check(h,(0,2),[(1,u,a),(F(1,2),v,b)]))
    rng = Random(2397)
    for _ in range(256):
        h = F(rng.randint(-7,7),4)
        steps = [(F(rng.randint(0,6),3),F(rng.randint(-8,8),3),
                  rng.choice([None,None,(0,1),(0,2),(-1,0)])) for j in range(6)]
        results.append(check(h,(F(1,4),F(9,4)),steps))
    counts = len(results),sum(a for a,b in results),sum(b for a,b in results)
    assert counts==(1228,492,442)
    print('Constructed cases, feasible, strictly narrower at one or more visits',*counts)
    article = Path(__file__).with_name('README.md').read_text()
    assert f'Of {counts[0]:,} constructed cases, {counts[1]} were feasible. In {counts[2]} of those' in article
    # The largest initial gap reaches only 5/6 after the warm step.
    cycle = [(0,0,None),(1,-2,None),(2,4,None)]
    assert replay(0,3,cycle)[-1]==F(5,6)
    assert check(0,(0,3),cycle+[(1,-3,(1,1))])==(False,False)
    assert check(0,(0,3),cycle+[(1,-3,(F(3,4),)*2)])[0]
    half = F(1,2)
    missing = [(1,-half,(half,half)),(1,-half,None)]
    assert identify((0,2),cold_record(0,missing))[0]==(half,2)
    assert oracle(0,(0,2),missing)==(half,2)
    assert '| 0.5 | Missing | 0.5 to 2 |' in article
    for last,expected in [(F(3,4),(1,1)),(1,(F(3,2),2))]:
        steps = [(1,-half,(half,half)),(1,-half,(last,last))]
        assert check(0,(0,2),steps)[0]
        assert identify((0,2),cold_record(0,steps))[0]==expected
    inconsistent = [(1,-half,(half,half)),(1,-half,(F(1,4),)*2)]
    assert oracle(0,(0,2),[(1,-half,None),inconsistent[1]])==(F(1,4),)*2
    assert certificate((0,2),cold_record(0,inconsistent))==[0,1]
    assert check(0,(0,2),inconsistent)==(False,False)
    for u,v,goal in [(-1,1,F(2,5)),(0,0,F(1,5))]:
        steps = [(1,u,None),(1,v,(0,0))]
        assert cold_record(0,steps)[-1]==(1,0,(0,0))
        assert replay(0,F(4,5),steps)[-1]==goal
    # After k liquid updates, shrinking a measured interval by a factor
    # of 2**k can still leave the full original uncertainty.
    for k in (1,4,16):
        steps = [(1,0,(0,0))]*k+[(1,-2,(0,F(1,2**k)))]
        assert identify((0,1),cold_record(0,steps))[0]==(0,1)
    for initial,record in [((-1,2),[]),((0,1),[(-1,0,None)]),((0,1),[(0,-1,None)]),
                           ((0,1),[(1,1,(2,1))])]:
        try:
            identify(initial,record)
        except ValueError:
            continue
        raise AssertionError('invalid bounds accepted')
    print('PASS fixed pulses, phase splits, containment and endpoint witnesses')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
