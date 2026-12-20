"""Check table entries, two worked examples, plotted values and primary claims."""
from fractions import Fraction as Q
from pathlib import Path
from xml.etree import ElementTree as ET

from check_position import snapshots

HERE = Path(__file__).resolve().parent


def check(text, paper, chart):
    rows = [r.split() for r in (HERE/'position.txt').read_text().splitlines()]
    data = {(Q(r[1]), int(r[2]), r[3]): Q(r[4]) for r in rows if r[0] == 'case'}
    comparisons = [r.split('|')[1:-1] for r in text.splitlines() if ' versus ' in r and r.startswith('|')]
    assert len(comparisons) == 7
    assert [s.strip() for s in comparisons[0][1:]] == ['e = 0', 'e = 1/4', 'e = 1', 'e = 4']
    actual = {}
    for pair, *cells in comparisons[1:]:
        a, _, b = pair.lower().split()
        for e, cell in zip((0, Q(1,4), 1, 4), cells, strict=True):
            gaps = [data[e,x,a]-data[e,x,b] for x in range(-6, 7)]
            counts = (sum(v < 0 for v in gaps), gaps.count(0), sum(v > 0 for v in gaps))
            assert cell.strip() == ' / '.join(map(str, counts))
            actual[e, a, b] = counts
    assert len(actual) == 24
    assert actual[1,'change','final'] == (5, 1, 7)
    assert actual[1,'levels','change'] == (13, 0, 0)
    assert 'helped at five positions, tied at one and hurt at seven' in text
    assert 'all 13 probe positions' in text
    assert 'five of 13 positions, tied at one and increased it at seven' in paper
    assert 'relative to the change alone at all 13 positions' in paper

    for x in range(-6, 7):
        assert data[0,x,'levels'] == 0
        assert all(data[4,x,m] == 1 for m in ('final', 'change', 'moved'))
        assert data[4,x,'levels'] == (Q(8,9) if x >= 3 else 1)
    assert data[0,0,'change'] == data[0,1,'change'] == Q(9,10)
    table = snapshots()
    assert table[-7][1] == 32 and table[-6][2] == Q(280,9)
    assert table[-6][0] == Q(352,9)
    assert max(abs(v-31) for v in (table[-7][1],table[-6][2])) == 1
    for x, slope, expected in ((-6,-8,[1,Q(1,2),Q(1,4)]), (4,9,[Q(2,9),Q(4,9),Q(2,9)])):
        patches = [table[x+k] for k in (-1, 0, 1)]
        assert all(b-a == slope for _,a,b in patches)
        gap = min(abs(p[0]-q[0]) for j,p in enumerate(patches) for q in patches[j+1:])
        assert gap == (Q(64,9) if x < 0 else Q(128,9))
        assert [data[1,x,m] for m in ('final','change','levels')] == expected
    assert '280/9' in text and '128/9 exceeds 9 + 2' in text

    boxes = {b.get('id'): b for b in ET.fromstring(chart).iter() if b.get('id')}
    assert len(boxes) == 39
    for j, mode in enumerate(('final', 'change', 'levels')):
        for x in range(-6, 7):
            bar = boxes[f'{mode}_{x}']
            h = Q(bar.get('height'))
            assert abs(h - data[1,x,mode]*252) <= Q(1,100000)
            assert Q(bar.get('y')) + h == 404
            assert int(bar.get('x')) == 83+(x+6)*71+17*j


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    text = (HERE/'PositionResults.md').read_text()
    paper = (HERE.parent/'PAPER.md').read_text()
    chart = (HERE/'position.svg').read_text()
    check(text, paper, chart)
    originals = [text, paper, chart]
    for i, a, b in ((0, '5 / 1 / 7', '7 / 1 / 5'), (0, '280/9', '279/9'),
                    (1, 'five of 13 positions', 'six of 13 positions'),
                    (2, 'id="change_0"', 'id="change_7"')):
        copies = originals.copy()
        copies[i] = copies[i].replace(a, b)
        try:
            check(*copies)
        except (KeyError, AssertionError):
            continue
        raise AssertionError('mutated claim accepted')
    print('PASS 24 counts, witnesses, 39 bars, primary claims and four rejected mutations')
