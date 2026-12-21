"""Analytic meridian contrasts in a mostly clear synthetic field."""
from math import pi, sqrt
import numpy as np
from geometry import distances, reduce_sites, decisions, close


def test():
    # Early opening pi/3 about -pi/4, late opening +/- pi/2 about 0.
    # Chord lengths 1 and sqrt(2), dot product +/-1 before transport.
    r = sqrt(2)
    a = (pi/6)**2
    P = np.array([1, 3-2*r, a, 3-2*r, 4*r-2])
    M = np.array([5, 3+2*r, 25*a, 7-2*r, 6+4*r])
    angles = np.zeros((164, 4, 16))
    for rotation in (False, True):
        scores = []
        for i, (single, other) in enumerate(((M, P), (P, M), (P, M), (M, P))):
            angles.fill(0.)
            repeats = 2 if i < 2 else 1
            for row, site, kind in [(81, 15, single), (30, 0, other), (30, 1, other)][:1+repeats]:
                k = 3 if kind is P else -3
                angles[row, :, site] = np.array([-1, -5, k, -k])*pi/12
            field = np.stack((np.sin(angles), np.zeros_like(angles), np.cos(angles)), axis=-1)
            d = distances(field, rotation)
            close(d[81, 15]**2, single)
            scores.append((reduce_sites(d, False), reduce_sites(d, True)))
            close(scores[-1][0], np.sqrt((single+repeats*other)/2624))
            close(scores[-1][1], np.sqrt(single/2608))
            if i == 1:
                field[81, 2:, 14:16] = field[81, 2:, 14:16][:, ::-1].copy()
                close((distances(field, rotation)[..., 0]**2).sum(), 13.)
        for i, j, sign, cert in [(0, 0, '+', '?'), (0, 1, '-', '-'),
                                (2, 0, '=', '?'), (2, 1, '+', '+')]:
            assert decisions(scores[i][j], scores[i+1][j]) == (3*sign, cert)
    print('PASS two meridian reductions, zero sites, exclusion, misregistration and decisions')


if __name__ == '__main__':
    test()
