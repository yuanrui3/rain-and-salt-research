"""Exact error differences as a function of the control magnitude."""
from fractions import Fraction as F
import patch_selection as p


def delta(keys, m):
    if not keys:
        return None
    return sum((abs(abs(j)-F(m))-abs(j) for j in keys if j), F()) / len(keys)


def crossings(keys):
    if not keys:
        return None
    knots = sorted({abs(j) for j in keys} | {0})
    if len(knots) == 1:
        raise ValueError('all magnitudes tie')
    roots = set()
    for a, b in zip(knots, knots[1:]):
        left, right = delta(keys, a), delta(keys, b)
        if not left and not right:
            raise ValueError('tie interval')
        if left * right <= 0:
            roots.add(a - left * (b-a) / (right-left))
    slope = F(sum(j != 0 for j in keys), len(keys))
    last = knots[-1]
    if delta(keys, last) <= 0:
        roots.add(last - delta(keys, last) / slope)
    return sorted(roots)


def report():
    sets = {name: set(selected) for name, _, selected, _ in p.runs()}
    sets['intersection'] = sets['patch'] & sets['pooled']
    sets['all'] = set(p.GRID)
    for name, keys in sets.items():
        roots = crossings(keys)
        if roots is None:
            print(name, 'unavailable')
            continue
        assert len(roots) == 2 and roots[0] == 0
        print(name, len(keys), *roots, delta(keys, 6), delta(keys, 11))


if __name__ == '__main__':
    report()
