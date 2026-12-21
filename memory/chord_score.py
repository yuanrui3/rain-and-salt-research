"""Classify exact chord cases with a separate registered roughness calculation."""
from math import cos, sin, fsum, tau
from pathlib import Path
import numpy as np
from chord import classify


def coefficients(uv,instance):
    phase = np.random.default_rng(instance).uniform(0,tau,size=4)
    waves = ((3.1,1.7,.44),(-1.9,5.7,-.32),(7.9,-2.3,.18),(6.4,8.2,.26))
    heights,slopes = [],[]
    for x,y in uv:
        angles = [tau*(a*x+b*y)+p for (a,b,w),p in zip(waves,phase)]
        h = 3.2*fsum(w*cos(t) for (_,_,w),t in zip(waves,angles))-.9
        heights.append(h)
        slopes.append(.42+.0352*cos(angles[2])*sin(angles[0]))
    return np.array(heights),np.array(slopes)


def check_formula(states):
    from bound import prior
    ids = np.arange(len(states))
    expected = prior.trial.pairs.surface(states,ids,'reference',None)[...,3]
    counts = []
    for j,uv in enumerate(prior.trial.pairs.coordinates()):
        h,b = coefficients(uv,100+j)
        counts.append(len(set(h)))
        assert counts[-1] >= 5
        f = states[ids%4==j,...,None]
        actual = .09+f*(b+.1088*np.tanh(h+1.8*f))
        np.testing.assert_allclose(actual,expected[ids%4==j],atol=1e-12,rtol=0)
    return counts


def run():
    from bound import prior, arrivals, classify as collision
    f = prior.inputs()
    rows = []
    archive = Path(__file__).with_name('results.txt').read_text().splitlines()
    for step in (2,10):
        counts = check_formula(f[step])
        same,top = collision(arrivals(step),8)
        expected, = [line.split() for line in archive if line.split()[:2]==[str(step),'8']]
        assert (int(same.sum()),top)==tuple(map(int,expected[2:4]))
        cases = f[step][same].reshape(-1,4)
        tally = classify(cases)
        assert sum(tally)==len(cases)
        assert tally == classify(cases[:,[2,3,0,1]]) == classify(cases[:,[1,0,3,2]])
        rows.append((step,*counts,len(cases),*tally))
    return rows


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    print('step heights0 heights1 heights2 heights3 collisions identical static reversed unattainable')
    for row in run():
        print(*row)
