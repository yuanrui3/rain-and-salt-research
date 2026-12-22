"""Check the paired absolute-error decomposition against released aggregates."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return (ROOT / name).read_text()


def overlap(x, y):
    return min(abs(x), abs(y)) if x*y > 0 else 0


def identity():
    # Pair endpoints by action, then pair the two signed responses by order.
    for h, m, j, k in product(range(-4, 5), repeat=4):
        a, b = h-m, j-k
        assert abs(a) + abs(b) == abs(a-b) + 2*overlap(a, b)
        total = abs(h) + abs(m) + abs(j) + abs(k)
        assert total == abs(a-b) + 2*(overlap(a, b) + overlap(h, m) + overlap(j, k))
    target = D('-0.4'), D('-0.2')
    estimate = D('-0.3'), D('-0.1')
    assert target[0]-target[1] == estimate[0]-estimate[1] == D('-0.2')
    assert overlap(*(x-y for x, y in zip(estimate, target))) == D('0.1')


def check_scores(text, archive):
    rows = [s.split() for s in archive.splitlines()]
    displayed = []
    for step in ('2', '10'):
        values = []
        for arm in ('WeatherFlag', 'Combined'):
            record, = [r for r in rows if r[:3] == ['overall', step, arm]]
            groups = [r for r in rows if r[:3] == ['class', step, arm]]
            assert sorted(r[3] for r in groups) == ['negative', 'positive', 'unresolved']
            counts = [sum(map(int, r[4:7])) for r in groups]
            assert sum(counts) == 512 and min(counts) > 0
            e, a, i = map(D, record[3:6])
            for col, score in enumerate((e, a, i), 7):
                reconstructed = sum(n*D(r[col]) for n, r in zip(counts, groups))/512
                assert abs(reconstructed-score) <= D('1e-10'), 'class weights'
            metrics = e, a, i, e-a/2, a-i/2
            values.append(metrics)
            # Even adversarial rounding of two ten-place inputs changes
            # the derived value by at most 0.75 units in their last place.
            digits = []
            for x in metrics:
                lo, hi = (format(x+t*D('7.5e-11'), '.6f') for t in (-1, 1))
                assert lo == hi
                digits.append(lo)
            displayed.append('| ' + ' | '.join([step+' s', arm, *digits]) + ' |')
        old, new = values
        assert all(x > y for x, y in zip(old[:4], new[:4])) and old[4] < new[4]
    assert [s for s in text.splitlines() if re.match(r'^\| \d+ s ', s)] == displayed, 'table'


def verify_from_branches(archive):
    """Compare direct overlap on training branches with the aggregate calculation."""
    sys.path.insert(0, str(ROOT / 'chronology'))
    from predict import forecast, study
    states = study.base.inputs()
    for step in (2, 10):
        truth = states[step]
        estimates = forecast(step, truth)
        for name in ('WeatherFlag', 'Combined'):
            errors = estimates[name] - truth
            assert errors.shape == (512, 2, 2)
            across_actions, across_orders = [], []
            for wet, cold in errors.tolist():
                across_actions.extend((overlap(*wet), overlap(*cold)))
                across_orders.append(overlap(wet[1]-wet[0], cold[1]-cold[0]))
            row, = [s.split() for s in archive.splitlines()
                    if s.startswith(f'overall {step} {name} ')]
            e, a, i = map(float, row[3:6])
            assert abs(sum(across_actions)/1024 - (e-a/2)) < 1e-9
            assert abs(sum(across_orders)/512 - (a-i/2)) < 1e-9


def check_controls(text):
    rows = [s.split() for s in read('contact/witness.txt').splitlines()]
    offset = [r[2:6] for r in rows if r[:2] == ['sample', 'offset']]
    assert offset == [[str(t), '40', '40', '0'] for t in range(6, 13)]
    assert 'case ordinary 12 observed bracket/8/9/3 0 0 0'.split() in rows
    assert 'case short 10 observed censored/10 0 0 0'.split() in rows
    assert '40 µm' in text and 'All seven differences stayed correct' in text
    melt = read('coupled/melt.txt')
    denominators = re.findall(r'^(?:test|longer): (\d+) of 256 branches', melt, re.M)
    events = re.findall(r'^stream\s+(\d+)\s+', melt, re.M)
    assert len(events) == len(denominators) == 2
    for n, d, group in zip(events, denominators, ('ordinary', 'longer')):
        assert f'{n} of {d} clear {group} branches' in text
    rows = [s.split() for s in read('cancellation/results.txt').splitlines()]
    cells = [r for r in rows if r[:1] == ['cell'] and r[3] == 'normal']
    assert {tuple(r[1:5]) for r in cells} == set(product(
        ('2', '10'), ('Combined', 'WeatherFlag'), ('normal',), ('table', 'neural')))
    assert len(cells) == 8 and all(D(r[7]) > D(r[5]) for r in cells)
    assert sum(D(r[10]) < D(r[8]) for r in cells) == 6
    assert 'six of eight normal comparisons' in text and 'Mean distance rose in all eight' in text


if __name__ == '__main__':
    identity()
    article = read('article/Action.md')
    records = [r.split() for r in read('memory/radius.txt').splitlines()[1:]]
    for step in ('2','10'):
        subset = [r for r in records if r[0]==step]
        assert len(subset)==len({r[1] for r in subset})==121
        base = sum(D(r[2]) for r in subset)/121
        extra = sum(D(r[4]) for r in subset)/121
        assert f'**{base:.5f}**' in article
        ceiling = extra.quantize(D('.0000001'),rounding='ROUND_CEILING')
        assert f'**at most {ceiling:.7f}**' in article
    scores = read('chronology/results.txt')
    check_scores(article, scores)
    paper = ROOT / 'PAPER.md'
    manuscript = (paper if paper.exists() else ROOT / 'Manuscript.md').read_text()
    for phrase in ('rose from 0.017988 to 0.020264', 'fell from 0.168704 to 0.115585'):
        assert manuscript.count(phrase) == 1
        assert all(number in article for number in re.findall(r'0\.\d+', phrase))
    verify_from_branches(scores)
    check_controls(article)
    for text, data, reason in [
        (article.replace('0.020264', '0.020263'), scores, 'table'),
        (article, scores.replace('0.1155850468', '0.1155850568'), 'class weights'),
    ]:
        try:
            check_scores(text, data)
        except AssertionError as exc:
            assert str(exc) == reason
        else:
            raise AssertionError('accepted a corrupted value')
    print('PASS paired action overlap, four archive rows, controls and two faults')
