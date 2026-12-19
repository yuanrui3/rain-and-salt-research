"""Exact, finite test of a material response followed by an instrument."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product

from witness import loss, require

GRID = tuple(F(j, 4) for j in range(4))
TIMES = range(13)
SPARSE = (0, 1, 6, 9, 12)


def simulate(a, b, erase=False):
    x = y = F(0)
    physical, observed = [], []
    for t in TIMES:
        if erase and t == 6:
            y = F(0)
        x = a*x + (1-a)*(80 if t in (2, 3) else 0)
        y = b*y + (1-b)*x
        physical.append(x)
        observed.append(y)
    return tuple(physical), tuple(observed)


def directly_at(a, b, t):
    """Sum just the two pulse responses. No trajectory needed."""
    x = y = F(0)
    for start in (2, 3):
        k = t-start
        if k >= 0:
            x += 80*(1-a)*a**k
            y += 80*(1-a)*(1-b)*sum(a**j*b**(k-j) for j in range(k+1))
    return x, y


def outcomes(values):
    last = next((t for t in reversed(TIMES) if abs(values[t]) > 10), None)
    if last is None:
        result = ('never',)
    elif last > 9:
        result = ('censored', 12)
    else:
        result = ('bracket', last, last+1, 11-last)
    require(loss(values) == result, 'loss rule')
    return abs(values[6]) > 10, result


def rounded(values):
    return tuple((v+F(1, 2)) // 1 for v in values)


def main():
    truth, exact = {}, {}
    erase_value = erase_status = 0
    for a, b in product(GRID, repeat=2):
        x, y = simulate(a, b)
        require(y == simulate(b, a)[1], 'exchange symmetry')
        require(all(directly_at(a, b, t) == (x[t], y[t]) for t in TIMES),
                'direct pulse response')
        require(rounded(directly_at(a, b, t)[1] for t in SPARSE)
                == tuple(rounded(y)[t] for t in SPARSE), 'sparse skip')
        kept, reset = simulate(a, b, erase=True)
        require(kept == x and y[:6] == reset[:6], 'unintended reset')
        erase_value += reset[6] != y[6]
        erase_status += outcomes(reset)[0] != outcomes(y)[0]
        truth[a, b] = (a, *outcomes(x))
        exact[a, b] = y

    print('16 ordered cases | ambiguous cases by endpoint')
    print('policy calibration classes rate status6 loss')
    for name, visits, transform in (('exact', TIMES, tuple),
                                    ('rounded', TIMES, rounded),
                                    ('sparse', SPARSE, rounded)):
        records = {p: transform(y[t] for t in visits) for p, y in exact.items()}
        for calibrated in (False, True):
            groups = defaultdict(list)
            for p, record in records.items():
                calibration = (80*(1-p[1]),) if calibrated else ()
                groups[record + calibration].append(truth[p])
            counts = [sum(len(g) for g in groups.values()
                          if len({row[i] for row in g}) > 1) for i in range(3)]
            print(name, 'yes' if calibrated else 'no', len(groups), *counts)
        if visits == TIMES:
            errors = [sum(outcomes(r)[i] != truth[p][1+i]
                          for p, r in records.items()) for i in range(2)]
            print('literal', name, 'status6 loss', *errors)
    print('erase readout at 6 | changed value status', erase_value, erase_status)
    for p, q in combinations(exact, 2):
        if exact[p] == exact[q] and truth[p][1] != truth[q][1]:
            print('first exact conflict | a b x6 y6 loss')
            for pair in (p, q):
                print(*pair, *directly_at(*pair, 6), *truth[pair][2])
            break
    else:
        print('no exact status conflict')


if __name__ == '__main__':
    main()
