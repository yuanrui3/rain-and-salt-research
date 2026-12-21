"""Rebuild both displayed tables without reading the summary rows."""
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent


def verify(text):
    records = (HERE/'drift.txt').read_text().splitlines()[2:68]
    assert len(records) == 66
    first, transitions, reversals = [], [], Counter()
    for channel, title in [('rough', 'Roughness'), ('normal', 'Normal')]:
        rows = [v for line in records if (v := line.split())[2] == channel]
        assert [int(v[0]) for v in rows] == list(range(33))
        assert all(v[12] == '0' for v in rows)
        a = rows[0]
        assert a[6] == a[10] == 'H'
        for i, bits in ((3, 8), (7, 7)):
            m, b, gap = [D(t)*10**6 for t in a[i:i+3]]
            first.append(f'| {title} | {bits} | {m:.3f} | {b:.3f} | {gap:+.3f} |')
        if channel == 'rough':
            assert D(a[7]) > 2*D(a[3])
        counts = Counter()
        for v in rows[1:]:
            def direction(x):
                return 0 if abs(x) <= D('1e-9') else (1 if x > 0 else -1)
            x, y = [direction(D(v[i+1])-D(v[i])) for i in (3, 7)]
            counts[x, y] += 1
            reversals[int(v[0])] += int(x != y)
        for x, label in enumerate(('decrease', 'tie', 'increase'), -1):
            numbers = ' | '.join(str(counts[x, y]) for y in (-1, 0, 1))
            transitions.append(f'| {title}, {label} | {numbers} |')
    assert [s for s in text.splitlines() if s.startswith(('| Roughness', '| Normal'))] == first+transitions
    tally = Counter(reversals.values())
    assert len(reversals) == 32
    assert f'Both rankings changed in {tally[2]} assignments, one changed in {tally[1]} and neither changed in {tally[0]}.' in text
    assert f'at least one ranking in {32-tally[0]} assignments' in text
    assert 'none of the 66 eight-bit gaps' in text


if __name__ == '__main__':
    result = (HERE/'DriftResults.md').read_text()
    verify(result)
    for token in ('+109.310', '5 | 0 | 9', '11 assignments', '66 eight-bit'):
        try:
            verify(result.replace(token, 'changed'))
        except AssertionError:
            continue
        raise AssertionError(token)
    print('PASS both drift tables, paired counts and four rejected edits')
