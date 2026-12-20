"""Recover the manuscript's observation claims from lamp scores and action traces."""
from fractions import Fraction as F
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'contact'))
from test_witness import packet
from witness import assess


def check_contact(text, base, offset):
    for histories in (base, offset):
        result = assess(histories)
        assert result['storage'] == 'observed'
        assert result['effect'] == ('bracket', 8, 9, 3)
    rows = {(h['command'], h['policy']): h['rows'] for h in base}
    hit, miss = (rows[k, 'limited'] for k in ('hit', 'miss'))
    contact = [r['time'] for r in hit if r['contact'] and r['pressure'] > 0 and r['gap'] <= 0]
    assert contact == [2, 3] and hit[4]['gap'] > 0 and not hit[4]['contact']
    evicted, = [r['time'] for r in hit if r['reason'] == 'capacity']
    assert evicted == 6 and hit[5]['trace'] and not hit[6]['trace']
    assert rows['hit', 'ample'][6]['trace']
    delta = [a['level'] - b['level'] for a, b in zip(hit, miss, strict=True)]
    assert [i for i, v in enumerate(delta) if abs(v) > 10] == list(range(2, 9))
    for h in offset:
        original = rows[h['command'], h['policy']]
        errors = [b['level'] - a['level'] for a, b in zip(original, h['rows'], strict=True)]
        assert errors == ([0]*6 + [40]*7 if h['policy'] == 'limited' else [0]*13)
    assert 'the object lifted between seconds 3 and 4.' in text
    assert 'A capacity limit evicted its record at second 6.' in text
    assert 'fell below resolution only between seconds 8 and 9.' in text
    assert ('adding 0.04 mm to both levels from eviction onward changed all seven remaining '
            'readings in each branch while leaving every signed difference intact.') in text


def check_lamps(text, storm, joint):
    def raw(method, direction, col, view='resolved'):
        prefix = ['score', 'packed', 'all', method, view, str(direction)]
        record, = [r for r in storm if r[:6] == prefix]
        return F(record[col])

    def count_rising(i):
        return raw('both', i, 6) - raw('main', i, 6) > F(1, 10**9)

    assert sum(map(count_rising, range(1, 13))) == 10
    assert 'Ten of the twelve individual directions showed more drift.' in text
    for group, lamps, label in [('plane_full', range(1, 9), 'eight planar'),
                                ('outside_full', range(9, 13), 'four off-plane')]:
        header, = [r for r in joint if r[0] == group]
        assert header[1] == ','.join(map(str, lamps))
        row, = [r for r in joint if r[:3] == ['witness', group, 'uniform']]
        assert list(map(F, row[3].split(','))) == [F(1, len(lamps))]*len(lamps)

        def separate(method, col):
            return sum(raw(method, i, col)**2 for i in lamps)/len(lamps)
        ratio = float(separate('both', 6)/separate('main', 6))**.5
        assert ratio > 1 and f'{100*(ratio-1):.2f}% under {label} lamps' in text
        assert separate('both', 7) > separate('main', 7)
        resolved = separate('both', 6) - separate('main', 6)
        pooled = sum(raw('both', i, 6, 'pooled')**2 - raw('main', i, 6, 'pooled')**2
                     for i in lamps)/len(lamps)
        assert F(9, 10) < pooled/resolved < 1
        timing = (F(row[7]) - F(row[6]))/4
        total = F(row[13]) - F(row[12])
        assert timing > 0 and total == F(row[11])
        if group == 'outside_full':
            assert total - timing < -timing
        else:
            assert total > 0
    assert 'Averaging intensity over the 16 registered sites retained most of the increase.' in text
    assert 'averaged the squared drifts and errors within two groups' in text
    assert 'Error against the fixed synthetic reference rose in both groups.' in text
    assert ('Drift still rose in both groups. The accuracy ranking changed only for the '
            'four off-plane lamps.') in text


def run():
    text = (ROOT / 'PAPER.md').read_text()
    storm, joint = ([s.split() for s in (ROOT / 'area-average' / f).read_text().splitlines()]
                    for f in ('storm.txt', 'joint.txt'))
    def verify(article):
        check_contact(article.split('## 4. Interpretation and limits')[1], packet(), packet('offset'))
        check_lamps(article.split('### 3.1 ')[1].split('### 3.2 ')[0], storm, joint)
    verify(text)
    edits = [('seconds 3 and 4.', 'seconds 4 and 5.'),
             ('record at second 6.', 'record at second 8.'),
             ('only between seconds 8 and 9.', 'only between seconds 5 and 6.'),
             ('adding 0.04 mm', 'adding 0.4 mm'), ('all seven remaining', 'all six remaining'),
             ('17.71%', '17.70%'), ('15.65%', '15.66%'),
             ('Ten of the twelve', 'Nine of the twelve'),
             ('squared drifts and errors', 'signed drifts and errors'),
             ('changed only for the four off-plane', 'changed only for the eight planar')]
    for source, replacement in edits:
        try:
            verify(text.replace(source, replacement))
        except AssertionError:
            continue
        raise AssertionError(source)
    for group in ('plane_full', 'outside_full'):
        row, = [r for r in joint if r[:3] == ['witness', group, 'uniform']]
        # Preserve subtraction but reverse accuracy, without touching drift.
        row[12], row[13] = row[13], row[12]
        row[11] = str(-F(row[11]))
        try:
            verify(text)
        except AssertionError:
            pass
        else:
            raise AssertionError(group)
        finally:
            row[12], row[13] = row[13], row[12]
            row[11] = str(-F(row[11]))
    verify(text)
    print('PASS observation claims, ten altered statements and two swapped error records')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
