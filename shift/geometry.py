"""Exact cost intervals on binary endpoint fields using scaled integers."""
from fractions import Fraction
from itertools import product

import numpy as np

GRID = 2**20
SITES = 15*11
MODES = ('common', 'separate', 'local')
DIRECTIONS = tuple(product((-1, 0, 1), repeat=2))


def check_fields(*arrays):
    for v in arrays:
        if (v.shape != arrays[0].shape or v.ndim != 4 or v.shape[:3] != (2, 17, 13)
                or v.shape[-1] not in (1, 3) or not np.isfinite(v).all()):
            raise ValueError('expected two finite 17 by 13 scalar or vector fields')


def scaled(*arrays):
    check_fields(*arrays)
    # Every Python float is a dyadic rational. Convert before differencing.
    ratios = [[float(x).as_integer_ratio() for x in v.flat] for v in arrays]
    scale = max(b for row in ratios for _, b in row)
    converted = [np.array([a*(scale//b) for a,b in row], dtype=object).reshape(v.shape)
                 for row,v in zip(ratios, arrays)]
    return scale, converted


def core(v, dx=0, dy=0):
    return v[:, 1+dx:16+dx, 1+dy:12+dy, :]


def coefficients(gradient, target):
    # The constant term is identical in all quadrants. The other two
    # coefficients multiply r and r² along each vertex trajectory.
    centre = core(target)
    constant = (gradient*centre).sum(axis=-1)
    terms = []
    for dx, dy in DIRECTIONS:
        first = core(target, dx, 0)+core(target, 0, dy)-2*centre
        second = core(target, dx, dy)-centre-first
        terms.append(np.stack((constant, (gradient*first).sum(axis=-1),
                               (gradient*second).sum(axis=-1))))
    return np.stack(terms, axis=2).reshape(3, 2, 9, SITES)


class Bounds:
    def __init__(self, first, second, target):
        scale, (a, b, ref) = scaled(first, second, target)
        p, q = (v[1]-v[0] for v in (core(a), core(b)))
        self.denominator = SITES*scale**2*GRID**2
        self.intercept = int((p*p-q*q).sum())*GRID**2
        # Reference change is stamped minus unstamped.
        local = coefficients(np.stack((2*(p-q), 2*(q-p))), ref)
        separate = local.sum(axis=3)
        common = separate.sum(axis=1, keepdims=True)
        self.terms = {'common': common, 'separate': separate, 'local': local}

    def integers(self, mode, index):
        if mode not in MODES or type(index) is not int or not 0 <= index <= GRID:
            raise ValueError('invalid shift')
        a,b,c = self.terms[mode]
        costs = a*(GRID*GRID)+index*(b*GRID+c*index)
        return tuple(self.intercept+int(reduce(costs, axis=1).sum())
                     for reduce in (np.min, np.max))

    def values(self, mode, index):
        return tuple(float(Fraction(v, self.denominator)) for v in self.integers(mode, index))

    def crossing(self, mode):
        a,b = self.integers(mode, 0)
        assert a == b
        if a == 0:
            return 'tie'
        def strict(i):
            lo,hi = self.integers(mode, i)
            return hi < 0 if a < 0 else lo > 0
        if strict(GRID):
            return 'through_one'
        lo,hi = 0,GRID
        while hi-lo > 1:
            mid = (lo+hi)//2
            if strict(mid):
                lo = mid
            else:
                hi = mid
        assert strict(lo) and not strict(hi)
        return f'{lo}:{hi}'


def preference(lo, hi):
    if hi < 0:
        return 'first'
    if lo > 0:
        return 'second'
    if lo == hi == 0:
        return 'tie'
    return 'both_signs' if lo < 0 < hi else 'touches_zero'
