"""Validate the archive checks using only invented data."""
from decimal import Decimal as D
from itertools import product
from link_overlap import (CHANNELS, HEADER, check_failures, check_triples, direction,
                          reduction, validate_order)


def reject(fn, args, why):
    try:
        fn(*args)
    except ValueError as exc:
        assert str(exc) == why, exc
    else:
        raise AssertionError('accepted '+why)


def run():
    assert [direction(D(v)*D('1e-9')) for v in range(-2, 3)] == list('LTTTH')
    folds = [i % 4 for i in range(164)]
    # Constant squared magnitudes. Both removal rules leave all RMS values unchanged.
    energies = {(arm, channel): [k*k]*164 for arm, k in (('main', 1), ('both', 2))
                for channel in CHANNELS}
    rows = [HEADER] + [f'{i} {f} {c} 1 2 1 1 2 1 1 2 1 0 0 H H'
                       for i, f in enumerate(folds) for c in CHANNELS]
    labels, archive = reduction(folds, energies, rows)
    assert all(values == ['H']*164 for values in labels.values())
    assert len(archive) == 820
    for changed, reason in (
        (rows[:-1], 'length'),
        (rows[:1]+rows[2:4]+rows[1:2]+rows[4:], 'identity'),
        (rows[:2]+rows[1:2]+rows[3:], 'identity'),
        ([HEADER, rows[1].replace('0 0 ice', '0 2 ice')]+rows[2:], 'identity'),
        ([HEADER, rows[1]+' 0']+rows[2:], 'width'),
        (['other']+rows[1:], 'schema'),
    ):
        reject(validate_order, (changed, folds), reason)
    swapped = [HEADER, rows[1][:-1]+'L']+rows[2:]
    reject(reduction, (folds, energies, swapped), 'direction')
    # Preserve total energy and the fold mean but misattribute energy within
    # one fold. Only the check of the retained cases should notice this.
    moved = energies.copy()
    x = moved['main', 'ice'] = energies['main', 'ice'].copy()
    x[0], x[4] = 0.75, 1.25
    assert sum(x) == 164 and sum(x[::4]) == 41
    reject(reduction, (folds, moved, rows), 'objective order')
    triples = list(product('LTH', repeat=3))
    records = ['joint toy '+' '.join(t)+' 1' for t in triples]
    check_triples('toy', triples, records)
    reject(check_triples, ('toy', triples, records[1:]), 'joint count')
    reject(check_triples, ('toy', triples, records[:-1]+records[:1]), 'joint labels')
    summary = ['toy full 2 of 3 fail 1']
    check_failures('toy', 'full', [False, True, False], summary)
    reject(check_failures, ('toy', 'full', [True, False, False], summary), 'failure labels')
    print('PASS invented scores, threshold ties and eleven rejection checks')


if __name__ == '__main__':
    run()
