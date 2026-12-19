"""Scalar reconstruction of the published table without importing the simulator or study."""

from itertools import product
from math import cos, exp, fsum, hypot, pi, sin, sqrt, tanh
from pathlib import Path
import re

import numpy as np

HERE = Path(__file__).resolve().parent
FREQ = ((3.1, 1.7), (-1.9, 5.7), (7.9, -2.3), (6.4, 8.2))
PHASE = np.random.default_rng(0).random(4)*2*pi
MODEL = np.load(HERE.parent/'materials/calibration.npz', allow_pickle=False)


def frost(ab, schedule, t):
    # Exact affine maps for A and B. C has zero deposition.
    a, b = exp(-.23), exp(-.87)
    start = .25*a*b + .9*(1-a)*(b if ab else 1)
    d = .55*2/3
    multiplier = {'one': 1-d, 'four': (1-d/4)**4, 'truth': exp(-d)}[schedule]
    return .85*start*multiplier*exp(-.55*t/3600)


def material(point, f, mode):
    u, v = point
    angles = [2*pi*(u*x+v*y)+phase for (x, y), phase in zip(FREQ, PHASE)]
    s, c = list(map(sin, angles)), list(map(cos, angles))
    x = s+c+[2*f-1]
    if mode == 'neural':
        for i in '123':
            w, b = MODEL['w'+i], MODEL['b'+i]
            y = [bias+fsum(k*z for k, z in zip(col, x)) for col, bias in zip(w.T, b)]
            x = list(map(tanh, y)) if i != '3' else y
        dx, dy, dr = [min(1.5, max(-1.5, z)) for z in x]
    else:
        weights = (.44, -.32, .18, .26)
        r = tanh(3.2*fsum(a*b for a, b in zip(weights, c))+.9*x[-1])
        dr = .68*r+.22*c[2]*s[0]
        dx, dy = [(.65+.73*(1-r*r))*fsum(a*b*w[j]/hypot(*w)
                  for a, b, w in zip(weights, s, FREQ)) for j in (0, 1)]
    x, y = .14*f*dx, .14*f*dy
    length = hypot(x, y, 1)
    rough = min(1, max(.04, .09+(.42+.16*dr)*f))
    return x/length, y/length, 1/length, rough


def brightness(point, mode, ab, schedule, lamp, t):
    x, y, z, r = material(point, frost(ab, schedule, t), mode)
    side = (x, -x, y, -y)[lamp]
    return max(0, (3*side+4*z)/5)*(.3+.5*max(0, (side+3*z)/sqrt(10))**(2/r**2-2))


def rms(xs):
    return sqrt(fsum(x*x for x in xs)/len(xs))


def delta(a, b):
    return [x-y for x, y in zip(a, b)]


def results():
    sites = list(product((.125, .375, .625, .875), repeat=2))
    r = [(frost(True, s, 120)-frost(False, s, 120))/.85 for s in ('one', 'four', 'truth')]
    yield r+[r[1]-r[0]]
    for mode in ('reference', 'neural'):
        rough, length = [], []
        for pt in sites:
            a, b, c, d = [material(pt, frost(h, s, 120), mode)
                          for s in ('one', 'four') for h in (True, False)]
            change = [w-x-y+z for w, x, y, z in zip(c, d, a, b)]
            rough.append(change[-1])
            length.append(hypot(*change[:3]))
        yield [rms(rough), rms(length)]

        def response(schedule, order):
            out = []
            for point, i in product(sites, range(4)):
                t = 120+order*35*(2*i-3)
                out.append(brightness(point, mode, True, schedule, i, t)
                           -brightness(point, mode, False, schedule, i, t))
            return out

        one, four, truth = (response(s, 0) for s in ('one', 'four', 'truth'))
        g = delta(four, one)
        yield [rms(g), rms(delta(one, truth)), rms(delta(four, truth))]
        yield [rms(delta(response('truth', -1), response('truth', 1)))]
        probes = [delta(response('four', a), response('one', b))
                  for a, b in ((1, 1), (-1, -1), (-1, 1), (1, -1))]
        probes.append([(a+b)/2 for a, b in zip(probes[0], probes[1])])
        for p in probes:
            tied = sum(min(abs(v), abs(w)) <= 1e-10 for v, w in zip(p, g))
            opposite = sum(min(v, w) < -1e-10 and max(v, w) > 1e-10 for v, w in zip(p, g))
            yield [rms(p), rms(delta(p, g)), opposite, tied]


if __name__ == '__main__':
    rows = (HERE/'results.txt').read_text().splitlines()
    expected = list(results())
    if len(rows) != len(expected):
        raise ValueError('row count')
    for line, values in zip(rows, expected):
        observed = [float(n) for n in re.findall(r'(?<!\S)-?\d+(?:\.\d+)?', line)]
        np.testing.assert_allclose(observed, values, atol=1e-10, rtol=0, equal_nan=False)
    print('PASS independent scalar reconstruction', sum(map(len, expected)), 'entries')
