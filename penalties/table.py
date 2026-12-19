"""Full precision comparison under the fixed Table.md design."""
from fractions import Fraction as Q
from itertools import combinations
from math import fsum, hypot
from pathlib import Path

import numpy as np

import codes
from lookup import trial

HERE = Path(__file__).resolve().parent
TIE = Q(1, 10**14)
METHODS = ('base', 'frozen', 'neural', 'lookup')


def require(ok, reason):
    if not ok:
        raise AssertionError(reason)


def lookup_patch():
    fitted = trial.fit(*trial.training())
    direction, coeff = fitted
    uv = np.tile(codes.UV, (codes.N, 1))
    frost = np.repeat(np.arange(codes.N)/255, codes.P)
    features = trial._features(uv, frost, 0)
    dense = trial.basis(features, direction) @ coeff
    codes.same(trial.table_response(features, fitted), dense)
    knots = coeff[55:].reshape(24, 10, 3)
    scalar = []
    for x, f, expected in zip(features, frost, dense):
        # Scalar interpolation and correction, independently of the dense hats.
        index = 11.5*(1 + fsum(a*b for a, b in zip(x, direction)))
        index = min(23., max(0., index))
        left = min(int(index), 22)
        affine = [*x, 1.]
        quadratic = affine + [a*b for j, a in enumerate(x) for b in x[j:]]
        values = []
        for c in range(3):
            def sample(k):
                return fsum(a*b for a, b in zip(affine, knots[k, :, c]))
            main = fsum(a*b for a, b in zip(quadratic, coeff[:55, c]))
            values.append(main + (left+1-index)*sample(left) + (index-left)*sample(left+1))
        require(max(abs(a-b) for a, b in zip(values, expected)) <= 1e-10, 'interpolation')
        dx, dy, dr = [f*max(-1.5, min(1.5, a)) for a in values]
        length = hypot(.14*dx, .14*dy, 1.)
        rough = min(1., max(.04, .09+.42*f+.16*dr))
        scalar.append([.14*dx/length, .14*dy/length, 1/length, rough])
    field = trial.lookup(uv, frost, 0, 1, fitted)
    codes.same(field, scalar)
    return field.reshape(codes.N, codes.P, 4)


def observations():
    lines = (HERE/'codes.txt').read_text().splitlines()
    require(lines[0] == 'all 6906894 one 94178', 'case counts')
    prior = {tuple(row[:3]): list(map(float, row[3:])) for row in
             (line.split() for line in lines[2:])}
    require(len(prior) == len(lines)-2 == 14, 'prior rows')
    model = codes.load_model()
    ref = codes.patch('reference', model)
    results = {}
    for method in ('reference', *METHODS):
        field = lookup_patch() if method == 'lookup' else (
            ref if method == 'reference' else codes.patch(method, model))
        for stat, data in [('drift', field), ('error', field-ref)]:
            if method == 'reference' and stat == 'error':
                continue
            for channel, patch in [('roughness', data[..., 3:]), ('normal', data[..., :3])]:
                key = method, stat, channel
                results[key] = codes.metrics(patch)
                if method != 'lookup':
                    codes.same(results[key], prior.pop(key))
    require(not prior, 'unused prior results')
    # Enforce known affine identities only after checking their numeric values.
    for method, channel in [('base', 'roughness'), ('base', 'normal'), ('frozen', 'roughness')]:
        codes.same(results[method, 'drift', channel], 0.)
        codes.same(results[method, 'error', channel], results['reference', 'drift', channel])
        results[method, 'drift', channel] = np.zeros(4)
        results[method, 'error', channel] = results['reference', 'drift', channel]
    return results


def winners(lines, weight, margin):
    scores = {m: (1-weight)*s + weight*e for m, (s, e) in lines.items()}
    best = min(scores.values())
    return tuple(m for m in scores if scores[m]-best <= margin)


def intervals(lines, margin):
    # Intersect score_i <= score_j + margin for every rival j.
    spans = {}
    for m, (s, e) in lines.items():
        lo, hi = Q(0), Q(1)
        for other_s, other_e in lines.values():
            rhs = other_s-s+margin
            slope = (e-s)-(other_e-other_s)
            if slope > 0:
                hi = min(hi, rhs/slope)
            elif slope < 0:
                lo = max(lo, rhs/slope)
            elif rhs < 0:
                hi = Q(-1)
        if lo <= hi:
            spans[m] = (lo, hi)

    # Independent event sweep including intersections hidden above the minimum.
    breaks = {Q(0), Q(1)}
    for (s, e), (t, f) in combinations(lines.values(), 2):
        start, end = s-t, e-f
        if start == end:
            continue
        for level in {-margin, Q(0), margin}:
            w = (level-start)/(end-start)
            if 0 <= w <= 1:
                breaks.add(w)
    boundaries = sorted(breaks)
    for w in boundaries + [(a+b)/2 for a, b in zip(boundaries, boundaries[1:])]:
        active = tuple(m for m, (lo, hi) in spans.items() if lo <= w <= hi)
        require(active == winners(lines, w, margin), 'envelope disagreement')
    return spans


def report(results):
    print('lookup statistic channel all_rms all_max one_rms one_max')
    for (method, stat, channel), metrics in results.items():
        if method == 'lookup':
            print(method, stat, channel, *('%.12f' % x for x in metrics))
    for channel in ('roughness', 'normal'):
        for sample, col in [('all', 0), ('one', 2)]:
            # Preserve the binary RMS values without rounding to report precision.
            lines = {m: tuple(Q(float(results[m, stat, channel][col]))**2
                              for stat in ('drift', 'error')) for m in METHODS}
            exact = intervals(lines, Q(0))
            near = intervals(lines, TIE)
            print(channel, sample, 'fidelity', *winners(lines, Q(1), TIE))
            for m in METHODS:
                print(m, 'S E', *('%.15e' % float(n) for n in lines[m]))
                for label, spans in [('minimum', exact), ('within_tol', near)]:
                    if m not in spans:
                        print(m, label, 'empty')
                    else:
                        lo, hi = spans[m]
                        print(m, label, '%.14f %.14f' % (lo, hi),
                              'left', '+'.join(winners(lines, lo, TIE)),
                              'right', '+'.join(winners(lines, hi, TIE)))


if __name__ == '__main__':
    report(observations())
