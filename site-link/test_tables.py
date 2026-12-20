"""Validate every printed trajectory and count against the independently audited report."""
from pathlib import Path
import re

from audit import audit

ROOT = Path(__file__).resolve().parents[1]


def verify(text, supplement, report):
    rows = report.splitlines()
    total = rows[6].split()[1]
    first, second = (row.split()[2:] for row in rows[7:])
    crossing = [int(row.split()[1]) for row in rows[7:]]
    def show(row, bold=False):
        a, b, c = row
        return ', '.join([f'**{a}**' if bold else a, b, c])
    expected = ['| Tick | First history | Second history | Sorted readings in both |',
                '|---:|---|---|---|']
    for t, (a, b) in enumerate(zip(first, second, strict=True)):
        assert sorted(a) == sorted(b)
        highlight = a != b and t == crossing[0]
        expected.append(f'| {t} | {show(a, highlight)} | {show(b, highlight)} | {show(sorted(a))} |')
    expected += ['| Information retained | Distinct records | Ambiguous crossing records | '
                 'Histories with ambiguous crossing | Histories with ambiguous status at tick 3 | '
                 'Most possible crossing codes |', '|---|---:|---:|---:|---:|---:|']
    labels = ('Site labels at every visit', 'Sorted readings at every visit',
              'Sorted readings plus A at tick 2', 'Sum at every visit',
              'Sorted readings at ticks 2 and 4')
    for label, row in zip(labels, rows[1:6], strict=True):
        expected.append('| '+' | '.join([label]+row.split()[1:])+' |')
    assert expected == [row for row in text.splitlines() if row.startswith('|')]
    full, anchor, sums = (rows[j].split()[3] for j in (2, 3, 4))
    assert f'tick {crossing[0]} in one history and tick {crossing[1]} in another' in text
    assert f'We enumerated {total} distinct labelled histories.' in text
    assert f'{full} histories leave the crossing ambiguous.' in text
    assert f'reduces this count to {anchor}.' in text and f'leaves {sums} ambiguous.' in text
    assert f'ambiguous in {full} of {total} histories.' in supplement
    assert f'the second visit reduced the count to {anchor}.' in supplement
    assert f'mean at every visit left {sums} histories ambiguous.' in supplement


def check(text, supplement, report):
    audit(report)
    verify(text, supplement, report)
    count = 0
    for match in re.finditer(r'(?m)^\|.*$', text):
        for digit in re.finditer(r'\d+', match.group()):
            idx = match.start()+digit.start()
            altered = text[:idx]+'9'+text[idx:]
            try:
                verify(altered, supplement, report)
            except AssertionError:
                count += 1
            else:
                raise AssertionError('accepted table change')
    for token in ('230 of 825', 'to 110.', 'left 748'):
        try:
            verify(text, supplement.replace(token, 'wrong'), report)
        except AssertionError:
            count += 1
        else:
            raise AssertionError('accepted supplement change')
    print('PASS contact tables, supplement and', count, 'rejected alterations')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check((ROOT/'site-link/Results.md').read_text(encoding='utf8'),
          (ROOT/'SUPPLEMENT.md').read_text(encoding='utf8'),
          (ROOT/'site-link/results.txt').read_text(encoding='ascii'))
