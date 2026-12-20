"""Conditional mean loss and half diameter of finite observation classes."""
from fractions import Fraction as Q
from itertools import combinations
from math import sqrt

import numpy as np


def partition(labels):
    groups = {}
    for i, key in enumerate(labels):
        groups.setdefault(key, []).append(i)
    return list(groups.values())


def squared_distances(data):
    # Convert binary64 components before subtraction. Use a common dyadic unit.
    a = np.asarray(data, dtype=np.float64)
    if a.ndim != 3 or min(a.shape) == 0 or not np.isfinite(a).all():
        raise ValueError('expected finite scenarios by sites by components')
    terms = [float(v).as_integer_ratio() for v in a.flat]
    denominator = max(d for _, d in terms)
    integers = [p*(denominator//d) for p, d in terms]
    width = a.shape[1]*a.shape[2]
    vectors = [integers[i:i+width] for i in range(0, len(integers), width)]
    scale = a.shape[1]*denominator**2
    distances = {}
    for i, j in combinations(range(len(vectors)), 2):
        numerator = sum((x-y)**2 for x, y in zip(vectors[i], vectors[j], strict=True))
        distances[i, j] = Q(numerator, scale)
    return distances


def measure(data, labels, distances):
    a = np.asarray(data, dtype=np.float64)
    n = len(a)
    if n != len(labels):
        raise ValueError('one observation per scenario required')
    largest, edge = Q(0), None
    loss, determined = Q(0), 0
    estimate = np.empty_like(a)
    for group in partition(labels):
        estimate[group] = a[group].mean(axis=0)
        total = Q(0)
        for ij in combinations(group, 2):
            d = distances[ij]
            if d > largest or (d == largest and d > 0 and ij < edge):
                largest, edge = d, ij
            total += d
        if not total:
            determined += len(group)
        loss += total / len(group)
    exact = loss / n
    direct = np.sqrt(np.mean(np.sum((estimate-a)**2, axis=-1)))
    if abs(direct - sqrt(exact)) > 1e-12:
        raise ValueError('pairwise and direct scores disagree')
    return exact, largest/4, edge, determined
