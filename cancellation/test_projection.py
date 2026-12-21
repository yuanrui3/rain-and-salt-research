"""Independent geometric and scalar checks on constructed data only."""
from math import pi, sin, tan
from fractions import Fraction as F
import numpy as np
from projection import constant, pi_range, summary, percentage


def check():
    a, b = pi_range()
    assert float(a) == float(b) == pi
    lo, hi = constant()
    x, y = 1., pi/2
    for _ in range(60):
        z = (x+y)/2
        if tan(z) > 4*z:
            y = z
        else:
            x = z
    assert float(lo) <= pi*sin(z)**4/(2*z) <= float(hi)
    assert percentage(F(1, 3)) == '33.33%'
    assert percentage(F(1, 10000)-F(1, 10**21)) == '0.00%'
    assert summary(1, 1, 1, 1, 1)[-1] == 'unresolved'
    assert summary(1, 2, 1, 1, 4)[-1] == 'unresolved'
    assert summary(1, 1, 0, 1, 1)[-1] == 'falls'
    assert summary(1, 1, 2, 1, 1)[-1] == 'rises'
    # S lies on x. R rotates within xy. Integrate height and azimuth
    # separately with the correct spherical area measure.
    phi = 2*pi*(np.arange(65536)+.4)/65536
    z, weights = np.polynomial.legendre.leggauss(160)
    radial = np.dot(np.sqrt(1-z*z), weights)/2
    for turn in (0., .15, .5, .75, .913, 1.):
        for size in (.125, 1., 9.):
            a = np.cos(phi)
            b = size*np.cos(phi-turn*pi)
            opposite = a*b < 0
            t = np.hypot(1+size*np.cos(turn*pi), size*np.sin(turn*pi))
            m, f, elementary, sharper, _ = summary(1, size, float(t), 1, size**2)
            direct = radial*np.where(opposite, np.minimum(abs(a), abs(b)), 0).mean()
            assert abs(direct-float(m[0])) < 1e-7
            assert abs(opposite.mean()-turn) < 4e-5
            assert float(elementary) <= float(sharper) <= turn + 1e-14
    print('PASS angular constant, rounding, thresholds and 18 projected examples')


if __name__ == '__main__':
    check()
