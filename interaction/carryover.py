"""Exact arithmetic for the two flat baselines discussed in Carryover.md."""
from fractions import Fraction as F
from itertools import product


def residual(ratio, drainage):
    return ratio - (2 - drainage)


def bounds(ratio, drainage):
    half_digit = F(1, 200)
    values = []
    for dr, dd in product((-half_digit, half_digit), repeat=2):
        # Independent bookkeeping starting with 200 mass units.
        end = 200*(ratio+dr)
        left = 200 - 200*(drainage+dd)
        new = end-left
        values.append((new-200)/200)
    mid = residual(ratio, drainage)
    if (min(values), max(values)) != (mid-2*half_digit, mid+2*half_digit):
        raise AssertionError('display precision')
    return min(values), max(values)


if __name__ == '__main__':
    print('surface excess undrained conditional_residual display_low display_high')
    for name, r, d in [('PBL', '1.23', '0.78'), ('RBL', '1.19', '0.83')]:
        ratio, drainage = F(r), F(d)
        delta = residual(ratio, drainage)
        # Two possible balances. Either post-melt exchange or cycle-two
        # accumulation can account for the same conditional residual.
        for exchange in (F(0), delta):
            carried = 1-drainage+exchange
            added = 1+delta-exchange
            if carried < 0 or added < 0 or carried+added != ratio:
                raise AssertionError('balance')
        print(name, ratio-1, 1-drainage, delta, *bounds(ratio, drainage))
