"""Count equal-shift cases by grouping paths, without enumerating quadruples."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import floor
from pathlib import Path


def count():
    states = list(product((F(i, 4) for i in range(6)), (F(0), F(1, 2), F(1))))
    paths = defaultdict(Counter)
    errors = []
    readings = {}
    for p in states:
        w, r = p
        # Complement form of the cubic.
        z = max(0, 1-w)
        value = F(17, 20)*r*(1-z*z*(3-2*z))
        byte = floor(255*value + F(1, 2))
        readings[p] = value, byte
        errors.append(F(byte, 255)-value)
    for p, q in product(states, repeat=2):
        shift = tuple(b-a for a, b in zip(p, q))
        paths[shift][tuple(b-a for a, b in zip(readings[p], readings[q]))] += 1
    all_equal = same_value = same_code = same_both = 0
    peak = 0
    for freq in paths.values():
        all_equal += sum(freq.values())**2
        same_both += sum(n*n for n in freq.values())
        by_value, by_code = Counter(), Counter()
        for (val, code), n in freq.items():
            by_value[val] += n
            by_code[code] += n
        same_value += sum(n*n for n in by_value.values())
        same_code += sum(n*n for n in by_code.values())
        peak = max(peak, max(by_value)-min(by_value))
    return (len(states)**4, 2*(max(errors)-min(errors)), all_equal,
            all_equal-same_value, same_value-same_both, same_code-same_both, peak)


if __name__ == '__main__':
    rows = [s.split() for s in Path(__file__).with_name('grid.txt').read_text().splitlines()]
    expected = tuple(F(rows[i][j]) for i, j in
                     ((0, 1), (1, 1), (2, 1), (2, 3), (3, 1), (3, 3), (4, 1)))
    if count() != expected:
        raise AssertionError('path counts or extrema disagree')
    print('PASS grouped paths and exact rounding range')
