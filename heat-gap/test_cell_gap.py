"""Check fixed heat trajectories with constructed weather only."""
from pathlib import Path
from math import exp,log1p
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from transition.cell import advance,rates

NODES,WEIGHTS = np.polynomial.legendre.leggauss(16)


def change(h,a,b):
    if h<0 and a>0:
        return -h/a
    if h>0 and a<0:
        return log1p(-b*h/a)/b
    return float('inf')


def analytic(h,a,b,t):
    # Locate the crossing first, then evaluate the side of interest.
    cut = change(h,a,b)
    if h<0 or (h==0 and a<=0):
        if t<=cut:
            return h+a*t
        return a/b*(1-exp(-b*(t-cut)))
    if t>=cut:
        return a*(t-cut)
    return a/b+(h-a/b)*exp(-b*t)


def weighted_ice(h,a,b,t):
    # Integrate separately on each side, splitting at the known switch.
    cut = min(t,change(h,a,b))
    total = 0.
    for left,right in [(0,cut),(cut,t)]:
        for node,w in zip(NODES,WEIGHTS):
            s = (left+right+node*(right-left))/2
            total += w*(right-left)/2*b*exp(-b*(t-s))*max(0,-analytic(h,a,b,s))
    return total


def run():
    largest = 0.
    phases = set()
    count = 0
    def match(x,y):
        nonlocal largest
        diff = float(np.max(np.abs(np.asarray(x)-np.asarray(y))))
        assert diff<=1e-10,(x,y,diff)
        largest = max(largest,diff)
    for start in [(-1.,-.5),(-.2,.4),(0.,0.),(.2,.2),(.1,1.3),(-2.,0.)]:
        for seconds in (0,480,3600):
            state = np.array([[h,0.] for h in start])
            gap = start[1]-start[0]
            for air,sun,duration in [(-12.,-.5,3800),(16.,.85,7250),(-9.,-.3,8100),(10.,.6,1900)]:
                events = np.tile([.1,.4,duration,air,2.,sun,.3,4.,0.,85.,.1],(2,1))
                a,b = [float(x[0]) for x in rates(events)[:2]]
                assert b>0
                state_limit = gap
                goal = advance(state,events,seconds)
                h = state[:,0].copy()
                if seconds:
                    for offset in range(0,duration,seconds):
                        t = min(seconds,duration-offset)/3600
                        part = events.copy()
                        part[:,2] = t*3600
                        state = advance(state,part,seconds)
                        # Invert H_new + bt [H_new]+ = H_old + at.
                        expected = np.array([min(v+a*t,(v+a*t)/(1+b*t)) for v in h])
                        h = state[:,0]
                        match(h,expected)
                        match(np.maximum(-h,0),np.maximum(-expected,0))
                        ice = max(0,-h[0])-max(0,-h[1])
                        gap = (gap+b*t*ice)/(1+b*t)
                        match(gap,h[1]-h[0])
                        phases.add(int((h<0).sum()))
                else:
                    t = duration/3600
                    for s in [t/3,t/2,t]:
                        part = events.copy()
                        part[:,2] = s*3600
                        actual = advance(state,part,0)[:,0]
                        expected = np.array([analytic(v,a,b,s) for v in h])
                        match(actual,expected)
                        match(np.maximum(-actual,0),np.maximum(-expected,0))
                    cold,warm = [weighted_ice(v,a,b,t) for v in h]
                    gap = exp(-b*t)*gap+cold-warm
                    h = expected
                match(goal[:,0],h)
                match(goal[1,0]-goal[0,0],gap)
                assert -1e-10<=gap<=state_limit+1e-10
                state = goal
                count += 1
    assert phases=={0,1,2}
    print('PASS',count,'paired event updates. Maximum discrepancy',largest)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
