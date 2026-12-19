"""Check the reported discrepancies without calling the simulator or neural evaluator."""
from pathlib import Path
from math import cos, dist, fsum, hypot, sin, tanh, tau

import numpy as np

HERE = Path(__file__).resolve().parent
with np.load(HERE.parent / 'materials' / 'calibration.npz', allow_pickle=False) as weights:
    layers = [(weights['w'+i].T.tolist(), weights['b'+i].tolist()) for i in '123']
phase = np.random.default_rng(100).uniform(0, tau, 4)


def signal(x, y, film):
    if not film:
        return (0., 0., 1.), .09
    waves = ((3.1, 1.7), (-1.9, 5.7), (7.9, -2.3), (6.4, 8.2))
    angles = [p + tau*(a*(2*x+17)/34 + b*(2*y+13)/26)
              for (a, b), p in zip(waves, phase, strict=True)]
    values = [fn(t) for fn in (sin, cos) for t in angles] + [2*film-1]
    for level, (matrix, bias) in enumerate(layers):
        values = [b + fsum(u*v for u, v in zip(row, values, strict=True))
                  for row, b in zip(matrix, bias, strict=True)]
        if level < 2:
            values = list(map(tanh, values))
    a, b, c = [film*min(1.5, max(-1.5, v)) for v in values]
    vector = (.14*a, .14*b, 1.)
    return tuple(v/hypot(*vector) for v in vector), min(1., max(.04, .09+.42*film+.16*c))


def contrast(t):
    # All scoring times follow the wash. Compute film in sixteenths of a mm.
    for y in range(-6, 7):
        for x in range(-8, 9):
            dose = 8 if 4*x*x+9*y*y <= 144 else 0
            empty = 4 if y >= 0 else 0
            def remaining(amount):
                return 0. if t >= 14 else max(0, (amount if x > 0 else amount//2) - t + 8)/16
            z, w = remaining(empty), remaining(empty+dose)
            n, r = signal(x, y, z)
            m, s = signal(x, y, w)
            yield (z > 0, w > 0, abs(w-z), abs(s-r), dist(m, n))


def audit():
    report = (HERE/'results.txt').read_text().splitlines()
    assert report[0] == 'Restart comparisons 624 incompatible checkpoints rejected 6'
    assert (5+6+7+8)*2*3*4 == 624
    lines = iter(report[2:])
    for t in (10, 12, 14, 16):
        sites = list(contrast(t))
        edge = [v for v in sites if v[0] != v[1]]
        counts = [sum(v[2] > 0 for v in sites), sum(v[0] and v[1] for v in sites), len(edge)]
        for mode in ('ordinary', 'pressure', 'lost'):
            flag = int(t < 16 and mode == 'ordinary')
            for label, use in [('all', sites), ('unequal', edge)]:
                row = next(lines).split()
                assert row[:8] == list(map(str, [t, mode, flag, *counts, label, len(use)]))
                if not use:
                    assert row[8:] == ['NA']*3
                    continue
                expected = [fsum(v[k] for v in use)/len(use) for k in (2, 3, 4)]
                if mode != 'lost':
                    expected = [0.]*3
                for got, wanted in zip(row[8:], expected, strict=True):
                    assert abs(float(got)-wanted) <= 5.01e-10
    assert next(lines, None) is None
    print('PASS scalar audit of record flags, support and 24 discrepancy rows')


if __name__ == '__main__':
    audit()
