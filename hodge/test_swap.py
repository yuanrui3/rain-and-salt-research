"""Invented trajectories and paired score changes only."""
import numpy as np
from swap import eligible, errors, counts, TOL, SIZE


def run():
    h = np.zeros((9,2,SIZE))
    pairs,active = eligible(h)
    assert not active and sorted(set(pairs))==pairs
    def allowed(x,y,u,v):
        return (13*x+y,13*u+v) in pairs
    assert allowed(2,2,2,3) and allowed(2,2,3,2)
    assert not allowed(2,2,3,3) and not allowed(2,3,2,4)
    assert not allowed(0,2,1,2) and allowed(0,2,0,3)
    assert not allowed(2,0,2,1) and not allowed(2,12,3,0)
    i,j = 28,29
    h[-2,1,i] = .25
    assert (i,j) not in eligible(h)[0]
    h[-2,1,j] = .25
    assert eligible(h)[1]==[(i,j)]
    h[-2,1,j] = .5
    assert (i,j) not in eligible(h)[0]
    h[-2,1,j] = .25
    h[5,0,i] = .25
    assert (i,j) not in eligible(h)[0]
    for bad in (h[:8],h*np.nan,-h):
        try:
            eligible(bad)
        except ValueError:
            continue
        raise AssertionError('bad input')
    rng = np.random.default_rng(219)
    a,b,t = rng.integers(-5,6,(3,SIZE,2)).astype(float)
    ref,swaps = errors(a,b,t,pairs,412)
    for v,(i,j) in zip(swaps,pairs):
        copy = t.copy()
        copy[[i,j]] = copy[[j,i]]
        expected = np.sum((a-copy)**2-(b-copy)**2)/412
        assert abs(expected-v)<1e-14
    assert not errors(a,b,t,[],412)[1].size
    sample = TOL*np.arange(-2,3)
    assert counts(0,sample)==(0,0,2)
    assert counts(1,sample)==(1,3,0)
    assert counts(-1,sample)==(1,3,0)
    print('PASS eligibility, borders, invalid inputs, ties and',len(pairs),'two-site residual checks')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run()
