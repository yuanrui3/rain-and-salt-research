"""Rebuild the schedule tables and influential-pair example from the reports."""
from fractions import Fraction
from pathlib import Path


def check(text, here):
    scores = {}
    for line in (here/'transfer-schedule.txt').read_text().splitlines():
        fields = line.split()
        if fields[0] == 'minimum':
            assert fields[3:] == ['35', '20']
            assert 'or 35 readings' in text and '20 distinct minutes' in text
            continue
        k, fold, policy, n, first, second, *times = fields
        scores[int(k), fold, policy] = (int(n), int(first)+int(second), times)
    rows = [r.split() for r in (here/'transfer-ties.txt').read_text().splitlines()]
    sums = {(int(r[0]), r[1]): r for r in rows if r[2] == 'sum'}
    for k in (1, 4, 8, 16, 33):
        hist = [scores[k, f, s][1] for f in ('-1', 'pooled') for s in ('window', 'free')]
        assert '| ' + ' | '.join(map(str, [k, *hist])) + ' |' in text
        w, f = sums[k, 'window'], sums[k, 'free']
        ranges = [r[5]+'–'+r[6] for r in (w, f)]
        means = [f'{float(Fraction(r[7])):.2f}' for r in (w, f)]
        assert '| ' + ' | '.join([str(k), *ranges, *means]) + ' |' in text
        assert scores[k, '-1', 'repeat'][1] == 4 and scores[k, 'pooled', 'repeat'][1] == 0
    assert sums[33, 'free'][8] == '13' and sums[8, 'free'][8] == '0'
    assert scores[1, '-1', 'free'][2] == ['21']
    assert sum(scores[8, str(i), 'free'][0] == 0 for i in range(13)) == 5
    assert scores[8, '11', 'window'][:2] == (12, 5) and scores[8, '11', 'free'][1] == 0
    assert 'pair 11 contributed 12 of the 34 classes' in text
    assert 'Other equally good choices on the training data could reverse the result.' in text
    for line in (here/'transfer-lottery.txt').read_text().splitlines():
        k, tag, *z = line.split()
        if k == '8' and tag == 'common':
            assert z == ['15', '17', '18'] and '15, 17 or 18' in text
        if k == '8' and tag == 'comparison':
            nums = list(map(int, z))
            assert all(f'{n/sum(nums):.2%}' in text for n in nums)


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    doc = (root/'TransferSchedule.md').read_text()
    check(doc, root)
    for phrase in ('| 8 | 18 | 22 | 15 | 9 |', '97.38%', 'pair 11 contributed 12 of the 34 classes',
                   'Other equally good choices on the training data could reverse the result.'):
        try:
            check(doc.replace(phrase, 'removed'), root)
        except AssertionError:
            continue
        raise AssertionError(phrase)
