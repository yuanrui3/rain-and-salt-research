"""Independent threshold partitions and scalar targets for the drying calculation."""
from collections import Counter
from itertools import combinations
from math import sqrt
from pathlib import Path

import numpy as np

import reference as ref

HERE = Path(__file__).resolve().parent


def independent():
    levels = [[round(256*ref.thickness(x, y, 8, hit)) for x, y in ref.POINTS]
              for hit in (False, True)]
    zero, stamp = levels
    peak = max(stamp)
    choice = min(p for p, h in zip(ref.POINTS, stamp, strict=True) if h == peak)
    # For monotone drying, the number still wet determines each whole mask.
    observations = []
    for k in range(97):
        wet = sum(h > k for h in stamp)
        pair = (wet, sum(h > k for h in zero))
        sensor = max(peak-k, 0)
        observations.append([0, wet, pair, (pair, sensor >> 4), (pair, sensor >> 2),
                             (pair, sensor), k])
    return zero, stamp, observations, (*choice, peak)


def field(zero, stamp, clear=False):
    cached = {}
    def sample(x, y, h, k):
        u = h if clear and h > k else max(h-k, 0)
        if (x, y, u) not in cached:
            cached[x, y, u] = (u/256, *ref.surface(x, y, u/256))
        return cached[x, y, u]
    out = np.zeros((97, len(zero), 5))
    for pos, ((x, y), base, mark) in enumerate(zip(ref.POINTS, zero, stamp, strict=True)):
        for k in range(97):
            a = sample(x, y, mark, k)
            b = sample(x, y, base, k)
            out[k, pos] = np.subtract(a, b)
            if not clear:
                assert out[k, pos, 0] * 256 == min(mark-base, max(mark-k, 0))
    return {'film': out[:, :, 0], 'roughness': out[:, :, -1], 'normal': out[:, :, 1:4]}


def rms(a):
    return sqrt(np.sum(a*a) / (len(a)*221))


def check(text):
    off, on, rows, probe = independent()
    actual, masked = field(off, on), field(off, on, True)
    lines = iter(text.splitlines())
    assert next(lines).split() == ['sensor_xy_cm', str(probe[0]), str(probe[1]),
                                   'initial_units', str(probe[2])]
    names = ('none', 'stamp', 'both', 'depth16', 'depth4', 'depth1', 'loss')
    for label, obs in zip(names, zip(*rows, strict=True), strict=True):
        groups = [[i for i, key in enumerate(obs) if key == v] for v in set(obs)]
        histogram = Counter(map(len, groups))
        determined = sum(len(g) for g in groups if not np.ptp(actual['film'][g], axis=0).any())
        sizes = ','.join(f'{s}x{n}' for s, n in sorted(histogram.items()))
        assert next(lines).split() == ['classes', label, str(len(groups)), sizes,
                                       'unique_film', f'{determined}/97']
        for channel, target in actual.items():
            tag, method, which, rmse, bound, pair = next(lines).split()
            assert (tag, method, which) == ('score', label, channel)
            residual = np.empty_like(target)
            for g in groups:
                residual[g] = target[g] - target[g].sum(axis=0)/len(g)
            assert abs(rms(residual) - float(rmse)) <= 1e-12
            distances = {(i, j): np.sum((target[i]-target[j])**2)
                         for g in groups for i, j in combinations(g, 2)}
            best = max(distances.values(), default=0.)
            assert abs(sqrt(best/221)/2 - float(bound)) <= 1e-12
            if not best:
                assert pair == 'none'
            else:
                key = tuple(map(int, pair.split(',')))
                assert abs(sqrt(distances[key]/221)/2 - float(bound)) <= 1e-12
                if channel == 'film':
                    assert key == min(k for k, value in distances.items() if value == best)
    for method in ('carry', 'clear'):
        tag, name, *numbers = next(lines).split()
        assert (tag, name) == ('policy', method)
        for (key, target), value in zip(actual.items(), numbers, strict=True):
            estimate = target[:1] if method == 'carry' else masked[key]
            assert abs(rms(target-estimate) - float(value)) <= 1e-12
    assert next(lines, None) is None


def check_tables(text):
    lines = [r.split() for r in text.splitlines()]
    expected = []
    for values in lines:
        if values[0] == 'classes':
            errors = [r[3] for r in lines if r[:2] == ['score', values[1]]]
            assert len(errors) == 3
            expected.append([values[2], values[5], *[show(x) for x in errors]])
        if values[0] == 'policy':
            expected.append([show(x) for x in values[2:]])
    rows = [[v.strip() for v in line.split('|')[2:-1]]
            for line in (HERE/'ReturnResults.md').read_text().splitlines()
            if line.startswith('| ') and not line.startswith(('| Policy', '| New observation'))]
    assert rows == expected, (rows, expected)


def show(value):
    return f'{float(value):.6f}' if float(value) else '0'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check((HERE/'return_loss.txt').read_text())
    check_tables((HERE/'return_loss.txt').read_text())
    print('PASS threshold counts, direct means, diameters, witness losses and controls')
