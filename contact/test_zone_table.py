"""Cross-check the displayed counts and distances from the exact report."""
from fractions import Fraction as Q
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(report, article):
    rows = [s.split() for s in report.splitlines()]
    def one(*key):
        row, = [r for r in rows if r[:len(key)] == list(key)]
        return row[len(key):]

    assert one('boxes_by_dimension') == ['0', '2', '6']
    expected = []
    for name in ('masks', 'stamp_sum', 'both_sums', 'one_depth', 'two_depths'):
        counts, gaps = [], []
        cells = [r for r in rows if r[:2] == ['cell', name]]
        assert len(cells) == 8
        missed = sum(Q(r[3]) == 0 < Q(r[4]) for r in cells)
        assert one('grid_misses', name) == [str(missed)]
        for i, domain in enumerate(('grid', 'continuous')):
            n, points, edges, areas, square, gap, half, status = one('bound', name, domain)
            scores = [Q(r[3+i]) for r in cells]
            assert sum(x > 0 for x in scores) == int(n) == int(edges) + int(areas)
            assert points == '0' and max(scores) == Q(square)*221*256**2
            assert abs(sqrt(Q(square))-float(gap)) < 1e-12
            assert abs(sqrt(Q(square))/2-float(half)) < 1e-12
            assert (status == 'limit') == (i == 1 and name in ('masks', 'one_depth'))
            counts.append(f'{areas} + {edges}')
            gaps.append(f'{sqrt(Q(square)):.6f}' if Q(square) else '0')
        expected.append([*counts, str(missed), *gaps])
    table = [[v.strip() for v in line.split('|')[2:-1]] for line in article.splitlines()
             if line.startswith('| ') and not line.startswith('| Information')]
    assert table == expected
    for key in ('grid', 'continuous'):
        a, b, score = one('pair', 'both_sums', key)
        for xy in (a, b):
            assert '(' + xy.replace(',', ', ') + ')' in article
        assert f'{sqrt(Q(score)):.6f} mm RMS' in article


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report = (HERE/'zones.txt').read_text()
    text = (HERE/'ZoneResults.md').read_text()
    check(report, text)
    for old, new in [('0.052158', '0.052159'), ('1824/41', '1823/41'), ('1 + 0', '2 + 0')]:
        try:
            check(report, text.replace(old, new))
        except AssertionError:
            continue
        raise AssertionError(old)
    print('PASS exact table, two witnesses and three altered claims')
