"""Reanalyse the two archived stamp endpoints at both observation sets."""
from pathlib import Path
import numpy as np
import compare
from cohort import split, direction


def archived():
    lines = (Path(__file__).with_name('results.txt')).read_text().splitlines()
    shared, affected = {}, {}
    for line in lines:
        cells = line.split()
        if cells[:1] not in (['8'], ['10']):
            continue
        t = int(cells[0])
        if cells[1:4] == ['neural', 'action', 'error']:
            affected[t] = np.array(cells[4:], float)
        elif cells[1] in compare.METHODS:
            shared[t, cells[1]] = np.array(cells[6:8], float)
    return shared, affected


def evaluate():
    shared, affected = archived()
    table = compare.trial.fit(*compare.trial.training())
    a, b = [], []
    for t in (8, 10):
        state, truth = compare.matched(t)
        a.append((state, truth))
        b.append(np.all(state > 0, axis=0))
    first, last = b
    assert first.sum() == 119 and last.sum() == 56 and np.all(first[last])
    for method in compare.METHODS:
        errors = []
        for t, (state, truth), mask in zip((8, 10), a, b):
            pred = compare.render(state, method, table)
            diff = (pred[1] - pred[0]) - (truth[1] - truth[0])
            err = compare.distances(diff)
            errors.append(err)
            np.testing.assert_allclose(err[mask].mean(0), shared[t,method],
                                       rtol=0, atol=5.01e-10)
            if method == 'neural':
                changing = last & (state[1] != state[0])
                assert changing.sum() == 19
                assert np.all(err[last & ~changing] == 0)
                np.testing.assert_allclose(err[last].sum(0)/19, affected[t],
                                           rtol=0, atol=5.01e-10)
        for j, field in enumerate(('roughness', 'normal')):
            rows = [x[:,j] for x in errors]
            values = split(*rows, np.flatnonzero(first), np.flatnonzero(last))
            assert abs(values[0] - (shared[10,method][j] - shared[8,method][j])) <= 1.01e-9
            # Independent weighted comparison with sites that left the set.
            lost = first & ~last
            for row, value in zip(rows, (values[2], values[4])):
                alt = (row[last].mean()-row[lost].mean()) * lost.sum()/first.sum()
                assert abs(alt-value) <= 1e-12
            yield method, field, values


def report():
    results = list(evaluate())
    print('# Changes in material error as the jointly wet area shrinks')
    print()
    print('The [protocol](Cohort.md) defines A as the 119 jointly wet sites at 8 s and B '
          'as the 56 still jointly wet at 10 s. Positive values mean larger error. '
          'The total compares the two changing sets. Each time column compares the '
          'same sites at both times. Add the membership column immediately to its '
          'right to recover the total, up to rounding.')
    print()
    print('| Method | Channel | Total | Time on B | Membership at 8 s | Time on A | Membership at 10 s |')
    print('|---|---|---:|---:|---:|---:|---:|')
    for method, field, values in results:
        print(f'| {method} | {field} | ' + ' | '.join(f'{v:+.12f}' for v in values) + ' |')
    print()
    print('## Does the fixed set change the direction?')
    print()
    print('| Method | Channel | Changing set | Fixed B | Fixed A |')
    print('|---|---|---|---|---|')
    for method, field, values in results:
        print(f'| {method} | {field} | ' + ' | '.join(map(direction, (values[0], values[1], values[3]))) + ' |')
    print()
    print('These are signed changes in error under a synthetic film law. '
          'The two decompositions describe the same observations. Neither establishes causality. '
          'No jointly wet sites remain at 12 s, so the comparison stops at 10 s.')
    print()
    print('Run `python contact/cohort_score.py` to regenerate both tables.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report()
