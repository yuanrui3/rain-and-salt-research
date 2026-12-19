"""Reweight the released sign counts without making any new predictions."""
from fractions import Fraction as F
from pathlib import Path

GROUPS = ('positive', 'negative', 'unresolved')
SIZES = (486, 22, 4)
ARMS = ('WeatherFlag', 'Combined')
TOL = F('1.01e-10')


def exact(rows, *key):
    hits = [r[len(key):] for r in rows if tuple(r[:len(key)]) == key]
    if len(hits) != 1:
        raise ValueError(key)
    return hits[0]


def show(*values):
    return ' '.join(f'{float(x):.10f}' for x in values)


def score(correct, w):
    return (1-w)*F(correct[0], SIZES[0]) + w*F(correct[1], SIZES[1])


def fit(rows, step, arm):
    overall = list(map(F, exact(rows, 'overall', step, arm)))
    assert len(overall) == 6
    correct, errors = [], []
    for k, (name, size) in enumerate(zip(GROUPS, SIZES)):
        row = exact(rows, 'class', step, arm, name)
        counts = list(map(int, row[:3]))
        assert len(row) == 8 and min(counts) >= 0 and sum(counts) == size
        if k < 2:
            correct.append(counts[k])
        errors.append(list(map(F, row[5:8])))
        print('group', step, arm, name, *counts, show(*errors[-1]))
    for j in range(3):
        total = sum(n*e[j] for n, e in zip(SIZES, errors))/sum(SIZES)
        assert abs(total - overall[2+j]) <= TOL
    resolved = sum(SIZES[:2])
    pooled = F(sum(correct), resolved)
    balanced = score(correct, F(1, 2))
    assert score(correct, F(SIZES[1], resolved)) == pooled
    assert abs(balanced - overall[-1]) <= TOL
    print('fit', step, arm, sum(correct), resolved, show(pooled, balanced))
    return correct, errors, overall


def compare(rows, step):
    before, after = [fit(rows, step, arm) for arm in ARMS]
    delta = [b-a for a, b in zip(before[0], after[0])]
    pos, neg = (F(d, n) for d, n in zip(delta, SIZES))
    cut = None if neg == pos else -pos/(neg-pos)
    if cut is None or not 0 <= cut <= 1:
        print('no unique crossing in unit interval', step)
    else:
        assert score(before[0], cut) == score(after[0], cut)
        print('crossing', step, cut, show(cut))
        # Integer vote counts at each grid point with the denominators cleared.
        for i in range(10001):
            diff = (10000-i)*delta[0]*SIZES[1] + i*delta[1]*SIZES[0]
            pred = (i*cut.denominator-10000*cut.numerator)*(neg-pos)
            assert (diff > 0, diff == 0) == (pred > 0, pred == 0)
    contributions = []
    for k, (label, n) in enumerate(zip(GROUPS, SIZES)):
        change = [(b-a)*n/sum(SIZES) for a, b in zip(before[1][k], after[1][k])]
        contributions.append(change)
        print('contribution', step, label, show(*change))
    total = [sum(col) for col in zip(*contributions)]
    for j, v in enumerate(total):
        assert abs(v - (after[2][j+2] - before[2][j+2])) <= 2*TOL
    print('sum', step, show(*total))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    rows = [s.split() for s in Path(__file__).with_name('results.txt').read_text().splitlines()]
    print('group step fit reference positive negative zero scalar_MAE roughness_MAE normal_MAE')
    print('fit step arm correct resolved pooled balanced')
    print('contribution step reference delta_scalar delta_roughness delta_normal')
    for step in ('2', '10'):
        compare(rows, step)
    print('PASS counts, pooled and balanced scores, weighted means and crossing checks')
