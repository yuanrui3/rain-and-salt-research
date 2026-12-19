"""Verify the randomization variance and cell counts with integer coefficients."""
from collections import Counter
from fractions import Fraction
from itertools import product

from crossing import CELLS, allocated


def vector(weights):
    row = [16*weights.get(cell, 0) for cell in CELLS]
    assert all(x == int(x) for x in row) and sum(row) == 16
    return list(map(int, row))


def check(anchor):
    designs = [allocated(anchor, (p, g)) for p, g in CELLS
               if p != anchor[0] and g != anchor[1]]
    w = [vector(d) for d in designs]
    assert len(w) == 9 and all(sum(col) == 9 for col in zip(*w))
    i, j, _ = [k for k, (p, g) in enumerate(CELLS) if p != anchor[0] and g == anchor[1]]
    assert all(row[i]*row[j] == 0 for row in w)
    mixed = Fraction(2*sum(row[i]*row[j]-1 for row in w), 9*16**2)
    assert mixed == Fraction(-1, 128)

    pairs = list(product(w, repeat=2))
    for i, j in product(range(16), repeat=2):
        # Common denominator 81 * 4 * 16^2. Center each two-draw mean
        # by subtracting 2 in these units from each summed coefficient.
        variance = sum((a[i]+b[i]-2)*(a[j]+b[j]-2) for a, b in pairs)
        estimate = sum((a[i]-b[i])*(a[j]-b[j]) for a, b in pairs)
        half_single = 18*sum((a[i]-1)*(a[j]-1) for a in w)
        assert variance == estimate == half_single
    costs = Counter(len(set(a) | set(b)) for a, b in product(designs, repeat=2))
    assert costs == {4: 9, 6: 36, 7: 36}
    assert Fraction(sum(n*count for n, count in costs.items()), 81) == Fraction(56, 9)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for original in CELLS:
        check(original)
    print('anchors 16 ordered_pairs_per_anchor 81 mixed_difference -1/128')
    print('distinct_cells 4:9 6:36 7:36 mean 56/9')
    print('PASS 4096 quadratic entries across all anchors')
