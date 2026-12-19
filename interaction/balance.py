"""Exact readout check for Balance.md. All masses and times are constructed."""
from fractions import Fraction as F
from itertools import combinations, permutations, product

PASSES = tuple(map(''.join, permutations('ABCD')))
MELT = dict(zip('ABCD', (5, 3, 6, 5)))
COLD = dict(zip('ABCD', (14, 10, 15, 10)))
SIGN = dict(zip('ABCD', (1, -1, -1, 1)))


def require(condition):
    if not condition:
        raise AssertionError('readout disagreement')


def measure(schedule, mass, perturb):
    totals = dict.fromkeys('ABCD', 0)
    for t, label in enumerate(schedule):
        totals[label] += mass[label] + perturb(t, label, mass[label])
    return totals['A'] - totals['B'] - (totals['C'] - totals['D'])


def audit(schedule):
    n = len(schedule)//4
    times = [sum(i for i, s in enumerate(schedule) if s == label) for label in 'ABCD']
    matched = len(set(times)) == 1
    require(matched == all(2*t == n*(4*n-1) for t in times))
    moments = []
    for degree in range(3):
        m = sum(SIGN[s]*t**degree for t, s in enumerate(schedule))
        moments.append(m)
        # Separate perturbations, even when the same schedule is used twice.
        for mass, truth in ((MELT, 1), (COLD, -1)):
            observed = measure(schedule, mass, lambda t, s, v: t**degree)
            require(observed == n*truth + m)
    return matched, not any(moments), F(abs(moments[2]), n)


def mask_count(n):
    # Choose the two positive time slots directly in each block. Within
    # each sign, either label order works, giving four assignments per block.
    target = tuple(sum(t**d for t in range(4*n)) for d in (1, 2))
    masks = product(combinations(range(4), 2), repeat=n)
    count = 0
    for mask in masks:
        pos = [4*k+t for k, pair in enumerate(mask) for t in pair]
        if tuple(2*sum(t**d for t in pos) for d in (1, 2)) == target:
            count += 4**n
    return count


def run():
    print('passes schedules matched cancelled both min_abs_quadratic_if_matched')
    for n in (1, 2, 3):
        rows = [audit(''.join(order)) for order in product(PASSES, repeat=n)]
        costs = [q for matched, _, q in rows if matched]
        require(sum(c for _, c, _ in rows) == mask_count(n))
        require(len(costs) == (24 if n == 2 else 0))
        require(not any(a and b for a, b, _ in rows))
        if costs:
            require(min(costs) == 4)
        print(n, len(rows), len(costs), sum(c for _, c, _ in rows),
              sum(a and b for a, b, _ in rows), min(costs, default='none'))
    schedule = 'ABCDBADCCDABDCBA'
    require(audit(schedule) == (True, True, 0))
    print('case melt cold net net_error')
    clear = lambda t, s, v: 0
    melt = F(measure(schedule, MELT, clear), 4)
    for name, error, expected in (
            ('clean', clear, 0),
            ('first', lambda t, s, v: int(t == 0), F(1, 4)),
            ('gain', lambda t, s, v: v, -1),
            ('changing_A', lambda t, s, v: t if s == 'A' else 0, F(15, 2))):
        cold = F(measure(schedule, COLD, error), 4)
        net = cold - melt
        require(melt == 1 and cold == -1 + expected and net == -2 + expected)
        print(name, melt, cold, net, net+2)


if __name__ == '__main__':
    run()
