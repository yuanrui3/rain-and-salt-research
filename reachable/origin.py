"""Shared-start test in Origin.md. No sampled storms or learned parameters."""
from fractions import Fraction as F
from math import exp
import numpy as np

from nearby import B, X, LEFT, RIGHT, analytic, between, drift, cell, packed
from test_identity import advance_heat
from threshold_band import guaranteed, threshold_band

E = F('-8.43') / (85*B)
G = F(11, 85) / B
RHO = (1+B/360)**-48
LO, HI = between(80)
MID = (LO+HI)/2
START = E+(MID-E)/RHO**3
GRID = [F(1, 8*16**i) for i in range(5)]


def entries(eps, seconds):
    rho = (1+B*seconds/3600)**(-480//seconds) if seconds else exp(-float(B*X))
    centre = E+(START-E)*rho**3
    m = (1-rho)**2*G*eps
    return centre-m, centre+m


def replay(eps, seconds):
    def event(air, sun=0, rain=0):
        return [0, .5, 480, air, 1, sun, 0, 0, rain, 80, 0]

    wet = event(1-F('35.36')/11+eps, .1, 1)
    dry = event(1-eps)
    plain = event(1)
    states = np.array([[START, 0]]*2, float)
    direct = [START]*2
    for events, signs in [([plain, plain], (0, 0)), ([wet, dry], (1, -1)),
                          ([dry, wet], (-1, 1))]:
        weather = np.array(events, float)
        a, b, _, _ = cell.rates(weather)
        rates = [B*(E+s*G*eps) for s in signs]
        np.testing.assert_allclose(a, np.array(rates, float), atol=1e-14, rtol=0)
        np.testing.assert_allclose(b, float(B), atol=1e-14, rtol=0)
        states = cell.advance(states, weather, seconds)
        if seconds:
            direct = [advance_heat(h, level, B, F(seconds,3600), 480//seconds)
                      for h, level in zip(direct, rates)]
            np.testing.assert_allclose(states[:,0], np.array(direct,float), atol=1e-12, rtol=0)
        assert np.all(states[:,0] > 0) and not states[:,1].any()

    pair = entries(eps, seconds)
    if seconds:
        assert tuple(direct) == pair
    np.testing.assert_allclose(states[:,0], np.array(pair,float), atol=1e-12, rtol=0)
    expected = [analytic(F(h)) for h in pair]
    observed = []
    for i, steps in enumerate(((480,1440), (1440,480))):
        out = states.copy()
        for duration in steps:
            block = np.array([event(-3)]*2, float)
            block[:,2] = duration
            out = cell.advance(out, block, duration)
        target = [side[i] for side in expected]
        np.testing.assert_allclose(out, np.array([[-p,r] for p,r,_,_ in target],float),
                                   atol=1e-12, rtol=0)
        codes = packed(out)[:,2].astype(int)
        if eps:
            np.testing.assert_array_equal(codes, [c for _,_,_,c in target])
        observed.extend(codes.tolist())
    return (F(pair[1])-F(pair[0]), *drift(*expected)), ''.join(map(str, observed))


def tolerances(eps):
    pair = entries(eps,10)
    def ranges(radius):
        for h, goals in zip(pair, ((1,1),(0,1))):
            width = RHO**3*radius
            assert LEFT <= h-width <= h+width <= RIGHT
            for low, high, k in zip(analytic(h+width), analytic(h-width), goals):
                yield 255*low[2], 255*high[2], k
    r = (pair[1]-pair[0])/(2*RHO**3)
    a, b = threshold_band(ranges(F(0)))
    t = min(-a,b)
    assert r > 0 and t > 0
    assert guaranteed(ranges(r/4), t/4)
    assert not guaranteed(ranges(2*r), F(0))
    assert not guaranteed(ranges(F(0)), 2*t)
    return r, t


def run():
    m = (1-RHO)**2*G*GRID[0]
    assert E+G*GRID[0] < 0 and LEFT < LO-3*m < HI+3*m < RIGHT
    assert 0 < START < 3 and HI-LO == F(1,100*2**80)
    print('centre start retention max_offset')
    print(*(f'{float(v):.12g}' for v in (MID,START,RHO,m)))
    zero, observed = replay(F(0),10)
    assert not any(zero)
    exact = [v[3] for v in analytic(MID)]
    print('zero_control rational_codes', ''.join(str(k)*2 for k in exact),
          'vector_drift', int(observed[0])-int(observed[1])-int(observed[2])+int(observed[3]))
    print('seconds epsilon gap dP dR dF dcode codes heat_radius threshold_radius')
    for seconds in (10,2,0):
        for eps in GRID:
            result, codes = replay(eps, seconds)
            gap, p, rime, frost, byte = result
            assert gap > 0 and p == -gap*B*X/(1+B*X) and not rime
            radii = ['-', '-']
            if seconds == 10:
                inverse, reverse = replay(-eps, seconds)
                assert tuple(-v for v in result) == inverse
                assert codes == '1011' and reverse == '0111' and byte == 1 and frost < 0
                radii = [f'{float(v):.8e}' for v in tolerances(eps)]
            print(seconds, eps, *(f'{float(v):.8e}' for v in result[:4]), byte, codes, *radii)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
