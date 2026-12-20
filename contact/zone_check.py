"""Scalar event replay and independent verification of two-zone bounds."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product

import numpy as np

import reference as ref
from return_loss import scalar_loss


def vertices(length, weights, rows):
    # All vertices of a rectangle cut by lines through the origin must be
    # corners, intersections with an edge, or the origin itself.
    w, h = length
    candidates = {(0, 0), *product((-w, w), (-h, h))}
    for a, b in rows:
        if a:
            for y in (-h, h):
                candidates.add((Q(-b*y, a), y))
        if b:
            for x in (-w, w):
                candidates.add((x, Q(-a*x, b)))
    return max(weights[0]*x*x + weights[1]*y*y for x, y in candidates
               if abs(x) <= w and abs(y) <= h and all(a*x+b*y == 0 for a, b in rows))


def sensor_indices():
    points = ref.POINTS
    def index(positions):
        xy = min(positions, key=lambda p: (-ref.thickness(*p, 8, True), p))
        return points.index(xy)
    return [index(points), index(p for p in points if p[0] <= 0),
            index(p for p in points if p[0] > 0)]


def observe(pair, probes):
    # Use the scalar event formula, clipping before measuring any quantity.
    films = [[max(0, int(256*ref.thickness(x, y, 8, branch)) - pair[int(x > 0)])
              for x, y in ref.POINTS] for branch in (False, True)]
    off, on = films
    mask = tuple(bytes(h > 0 for h in z) for z in films)
    sums = (sum(on), sum(off))
    reads = tuple(on[i] for i in probes)
    observation = dict(masks=(), stamp_sum=sums[:1], both_sums=sums,
                       one_depth=reads[:1], two_depths=reads[1:])
    return films, mask, observation, [a-b for a, b in zip(on, off, strict=True)]


def diameter(vectors):
    if len(vectors) < 2:
        return 0
    field = np.asarray(vectors, dtype=np.int64)
    # An actual pair reaching the per-site range bound is globally optimal.
    bound = int(np.sum(np.ptp(field, axis=0)**2))
    if np.sum((field[-1] - field[0])**2) == bound:
        return bound
    # Otherwise search all pairs. Merge only identical columns, with multiplicity.
    vectors, counts = np.unique(field, axis=1, return_counts=True)
    best = 0
    for j in range(1, len(vectors)):
        best = max(best, int(np.max((vectors[:j] - vectors[j])**2 @ counts)))
    return best


def enumerate_grid(probes):
    assert probes == sensor_indices()
    by_mask = defaultdict(list)
    for u, v in product(range(97), repeat=2):
        films, mask, observed, target = observe((u, v), probes)
        if u == v:
            assert films == scalar_loss(u)
        by_mask[mask].append((observed, target))
    assert sum(map(len, by_mask.values())) == 9409
    results = {}
    for mask, samples in by_mask.items():
        maxima = {}
        for name in samples[0][0]:
            groups = defaultdict(list)
            for obs, vector in samples:
                groups[obs[name]].append(vector)
            maxima[name] = max(diameter(group) for group in groups.values())
        results[mask] = (maxima, len(samples))
    return results


def check_pair(name, left, right, expected):
    _, m1, a, x = observe(left, sensor_indices())
    _, m2, b, y = observe(right, sensor_indices())
    assert m1 == m2 and a[name] == b[name]
    assert sum((i-j)**2 for i, j in zip(x, y, strict=True)) == expected > 0
