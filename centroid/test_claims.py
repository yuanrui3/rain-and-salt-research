"""Tie snow comparisons in the article, supplement and study to the released data."""
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
from fractions import Fraction as F
from pathlib import Path
import re

from audit import audit

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ('S1', 'S2', 'S3')


def read(name):
    return (ROOT/name).read_text(encoding='utf8')


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def claims(text, *phrases):
    for phrase in phrases:
        need(text.count(phrase) == 1, 'claim '+phrase)


def lines(path):
    return [row.split() for row in read(path).splitlines()[1:]]


def study_evidence():
    complete = [r for r in lines('snow-angle/bounds.txt') if r[1] == '700']
    kept = [r for r in complete if r[3] == 'ok']
    need(len(kept) == 9 and len(complete) == 12, 'red directions')
    need(all(F(r[6]) <= F(1, 100) and F(r[14]) > F(3, 100) for r in kept), 'shape')
    joint = [list(map(int, r[2:])) for r in lines('joint-shape/counts.txt') if r[1] == 'all']
    need(len(joint) == 4 and sum(v[0] for v in joint) == 30, 'joint coverage')
    need(all(row[2:5] == row[5:8] for row in joint), 'joint thresholds')
    need(next(r[2:] for r in lines('joint-shape/counts.txt') if r[:2] == ['700', 'all'])
         == ['9', '3']+['0']*9, 'joint red')
    gaps = [r[5] for r in lines('joint-shape/bounds.txt') if r[3] == 'ok']
    need(len(gaps) == 30 and sum(g != '0:0' for g in gaps) == 6, 'joint gaps')
    infrared = next(r for r in lines('angular-shape/counts.txt') if r[:2] == ['1500','all'])
    need((infrared[2], infrared[6], infrared[12]) == ('6', '1', '6'), 'infrared checks')
    ratios = []
    for s in SAMPLES:
        row, = [r for r in lines('cross-view/bounds.txt') if r[:2] == [s, '700']]
        need(row[3] == row[4] and row[5:] == ['45', '0', '70', '60'], 'nominal pair')
        r = F(row[3])
        need(r > F(64, 1000), 'nominal discrepancy')
        ratios.append((1+r)/(1-r))
    return min(ratios), max(ratios)


def report_rows(name, cap):
    result = {}
    for row in lines(name+'/results.txt'):
        if row[0] != '41/20':
            continue
        if cap is not None:
            if row[1] != cap:
                continue
            row = row[1:]
        if row[1] in SAMPLES:
            need(row[1] not in result and len(row) == 7, 'duplicate response')
            result[row[1]] = row[2:]
    need(tuple(result) == SAMPLES, 'all specimens')
    return result


def counts(rows):
    labels = [r[-1] for r in rows.values()]
    n = tuple(labels.count(k) for k in ('excluded', 'unresolved', 'compatible'))
    need(sum(n) == 3, 'decisions')
    return n


def tables():
    ranges = audit(read('centroid/results.txt'))
    data = [report_rows('centroid', k) for k in ('0', '1/10', '1')]
    previous = [report_rows('aperture-balance', k) for k in ('0', '1/10', '1/4')]
    need(data[-1] == report_rows('receiver', None), 'unrestricted control')
    need(counts(previous[2]) == (2, 1, 0), 'quarter cap')
    need(all(r[2] == 'excluded' for r in data[-1].values()), 'unrestricted 1%')
    decisions = list(map(counts, previous[:2]+data))
    need(decisions == [(3, 0, 0)]*3+[(2, 1, 0), (0, 0, 3)], 'five percent')
    need(data[1]['S3'][-1] == 'unresolved', 'unresolved identity')
    smallest = min(D(r[0]) for r in data[0].values())
    need(smallest > D('5.44'), 'centred lower bound')
    comparison = ['| Receiver assumption | Excluded | Unresolved | Pair admitted |',
                  '|---|---:|---:|---:|']
    labels = ('Equal opposite weights', 'Up to 10% unmatched weight', 'Mean ray on axis',
              'Mean offset up to 10% of tangent radius', 'Unrestricted weights')
    for label, values in zip(labels, decisions, strict=True):
        comparison.append('| '+label+' | '+' | '.join(map(str, values))+' |')

    def error(row):
        a = D(row[0]).quantize(D('.01'), rounding=ROUND_FLOOR)
        b = D(row[1]).quantize(D('.01'), rounding=ROUND_CEILING)
        return f'{a}–{b}%'

    def ratio(value, upward):
        if value == 1:
            return '1'
        v = value*10**6
        n = -((-v.numerator)//v.denominator) if upward else v.numerator//v.denominator
        return f'{n//10**6}.{n%10**6:06d}'

    measured = ['| Maximum mean displacement | Largest A/B | S1 | S2 | S3 |',
                '|---|---:|---:|---:|---:|']
    for key, label, sample in zip((0, F(1, 10), 1), ('Zero', '10% of radius', 'Unrestricted'),
                                  data, strict=True):
        l, u = ranges[F(41, 20), key]
        row = [label, ratio(l, False)+'–'+ratio(u, True), *(error(sample[s]) for s in SAMPLES)]
        measured.append('| '+' | '.join(row)+' |')
    lo, hi = error(data[1]['S3']).rstrip('%').split('–')
    return '\n'.join(comparison), '\n'.join(measured), lo, hi


def verify(texts, evidence):
    paper, supplement, results = texts
    (a, b), (comparison, measured, lo, hi) = evidence
    claims(paper, 'all nine complete angular sweeps passed', 'within 5% for any of the three specimens',
           'allow all three pairs to fit at 5%', 'all three again exclude the model',
           'requires more than 5.44% adjustment', 'leaves that specimen unresolved',
           'The true detector response is unknown.',
           'It does not compare learned and conventional shading on real snow.')
    claims(supplement, comparison, f'spans {lo}% to {hi}%',
           f'ratios ranged from {float(a):.3f} to {float(b):.3f}',
           'relative correction exceeding 6.4%', 'six of the 30 complete sweeps',
           'first differences excluded it at 5% in one of six complete sweeps and third differences in all six')
    claims(results, measured, 'more than 5.44%', 'leaves the third sample unresolved')


def test():
    texts = (read('Appendices.md'), read('SUPPLEMENT.md'), read('centroid/Results.md'))
    evidence = study_evidence(), tables()
    verify(texts, evidence)
    edits = [(0, '5.44%', '5.45%'), (0, 'leaves that specimen unresolved', 'rules out that specimen'),
             (0, 'The true detector response is unknown.', 'The true detector response is known.'),
             (1, 'spans 4.99% to 6.43%', 'spans 5.01% to 6.43%'),
             (2, 'more than 5.44%', 'more than 5.45%')]
    for index, table in enumerate(evidence[1][:2], 1):
        for row in table.splitlines()[2:]:
            for m in re.finditer(r'\d+(?:\.\d+)?', row):
                edits.append((index, row, row[:m.start()]+'99'+row[m.end():]))
    for idx, phrase, wrong in edits:
        changed = list(texts)
        need(changed[idx].count(phrase) == 1, 'mutation coverage')
        changed[idx] = changed[idx].replace(phrase, wrong)
        try:
            verify(changed, evidence)
        except ValueError:
            continue
        raise ValueError('accepted altered text')
    print('PASS snow evidence, both tables and', len(edits), 'rejected alterations')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
