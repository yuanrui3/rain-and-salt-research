"""Reconcile the two archived margins before linking storm indicators."""
from collections import Counter
from decimal import Decimal as D
from itertools import product
from math import fsum, isfinite, sqrt
from pathlib import Path
import sys

from overlap import pattern, table

HERE = Path(__file__).resolve().parent
P = HERE.parent / 'penalties'
CHANNELS = ('ice', 'byte_rough', 'byte_normal', 'continuous_rough', 'continuous_normal')
RULES = ('full', 'fixed')
HEADER = ('index fold channel all_main all_both all_D fixed_main fixed_both fixed_D '
          'full_main full_both full_D score_change fit_change fixed_sign full_sign')


def require(ok, why):
    if not ok:
        raise ValueError(why)


def direction(x):
    return 'H' if x > D('1e-9') else 'L' if x < -D('1e-9') else 'T'


def validate_order(lines, folds):
    require(lines and lines[0] == HEADER, 'schema')
    require(len(lines) == 1 + len(folds)*len(CHANNELS), 'length')
    for n, line in enumerate(lines[1:]):
        i, j = divmod(n, len(CHANNELS))
        cells = line.split()
        require(len(cells) == 16, 'width')
        require(cells[:3] == [str(i), str(folds[i]), CHANNELS[j]], 'identity')


def reduction(folds, energy, lines):
    import summarize
    n = len(folds)
    validate_order(lines, folds)
    require(n == 164, 'pair count')
    prior, labels = {}, {}
    for channel in CHANNELS:
        arms = [list(map(float, energy[arm, channel])) for arm in ('main', 'both')]
        require(all(len(a) == n and all(isfinite(x) and x >= 0 for x in a)
                    for a in arms), 'pair energy')
        labels[channel] = [direction(D.from_float(sqrt(b)-sqrt(a)))
                           for a, b in zip(*arms, strict=True)]
        for j in range(-1, n):
            # Sum the retained energies afresh. Avoid subtracting almost equal totals.
            prior[j, channel] = tuple(
                D.from_float(sqrt(fsum(x for k, x in enumerate(a) if k != j)/(n-(j >= 0))))
                for a in arms)
    archive = summarize.read(lines, (folds, prior))
    for line in lines[1:]:
        r = line.split()
        i, channel = int(r[0]), r[2]
        for key, col in ((-1, 3), (i, 6)):
            for x, y in zip(prior[key, channel], r[col:col+2], strict=True):
                require(abs(x-D(y)) <= D('1e-9'), 'RMS mismatch')
        for k, col in enumerate((6, 9)):
            sign = direction(D(r[col+1])-D(r[col]))
            require(sign == r[14+k] == archive[i, channel][k], 'RMS sign')
    return labels, archive


def check_triples(prec, triples, lines):
    counts = Counter(triples)
    recorded = [s.split() for s in lines if s.startswith('joint '+prec+' ')]
    require(len(recorded) == 27, 'joint count')
    expected = {k: counts[k] for k in product('LTH', repeat=3)}
    require({tuple(r[2:5]): int(r[5]) for r in recorded} == expected, 'joint labels')


def check_failures(prec, rule, failures, lines):
    ids = ','.join(str(i) for i, value in enumerate(failures) if value) or 'none'
    prefix = f'{prec} {rule} '
    observed = [s for s in lines if s.startswith(prefix)]
    require(observed == [prefix + f'{failures.count(False)} of {len(failures)} fail {ids}'],
            'failure labels')


def run():
    sys.path.insert(0, str(P))
    import influence
    folds, scores, images = influence.predictions()
    energy = influence.collect(scores, images)
    labels, archive = reduction(folds, energy, (HERE/'scores.txt').read_text().splitlines())
    counts = (P/'influence.txt').read_text().splitlines()
    summary = (HERE/'summary.txt').read_text().splitlines()
    pending = []
    for prec in ('byte', 'continuous'):
        channels = ('ice', prec+'_rough', prec+'_normal')
        triples = list(zip(*(labels[c] for c in channels), strict=True))
        check_triples(prec, triples, counts)
        examples = [pattern(*triple) for triple in triples]
        for rule in RULES:
            col = ('fixed', 'full').index(rule)
            failures = [not pattern(*(archive[j, c][col] for c in channels))
                        for j in range(len(folds))]
            check_failures(prec, rule, failures, summary)
            pending.append((prec, rule, examples, failures))
    print('precision omission example_fail example_keep other_fail other_keep low high intersection')
    for prec, rule, examples, failures in pending:
        cells, joint, bounds = table(examples, failures)
        print(prec, rule, *cells, *bounds, ','.join(map(str, joint)) or 'none')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
