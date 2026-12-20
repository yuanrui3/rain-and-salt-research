"""Invented profiles only. No archive access."""
from fractions import Fraction as F
from itertools import product

from registration import constants, table
from strip import cells, adjustment
from check_strip import verify
from profiles import parse, report, score


def feasible(spans, error):
    # Test intersection by trying each endpoint as the common change.
    choices = []
    for k in range(3):
        choices.append([f-i+e for f, i, e in
                        product(spans[k+3], spans[k], (-2*error, 2*error))])
    return any(all(min(row) <= x <= max(row) for row in choices)
               for row in choices for x in row)


def controls():
    for spans in product([(0,0),(0,1),(1,1),(1,2)], repeat=6):
        e, ids = adjustment(spans)
        assert feasible(spans, e)
        if e:
            i,j = (k-1 for k in ids)
            assert not feasible(spans, e/2)
            assert 4*e == spans[i+3][0]-spans[i][1]-spans[j+3][1]+spans[j][0]
        else:
            assert ids is None

    lines = [[(0,0),(1,4),(3,8),(4,8)] for _ in range(6)]
    lines[3][1] = (1,8)
    lines[5].pop(2)
    _, r, kept, result = cells(lines, 4)
    assert r == 8 and kept == (4,4,4,4,4,3)
    assert result == [(0,None),(F(1,8),(1,2)),None,(0,None)]
    assert cells(lines, 2)[3] == [(0,None),(0,None)]
    shifted = [[(3*x-34, 7*y+1920) for x,y in row] for row in lines]
    assert cells(shifted, 4)[2:] == (kept, result)
    # Five bins place all interior points away from boundaries.
    reversed_x = [[(-x,y) for x,y in row] for row in lines]
    assert cells(reversed_x, 5)[3] == cells(lines, 5)[3][::-1]
    for sample in (lines, shifted, reversed_x):
        for n in (1, 2, 4, 5, 32, 64, 128):
            verify(sample, n, cells(sample, n))
    for scale in (F(1,2), 1, 2):
        points = [[(0,0),(1,100),(2,100)] for _ in range(6)]
        points[3][0] = (0,4*scale)
        got = cells(points, 2)
        verify(points, 2, got)
        assert got[3][0] == (scale/F(100), (1,2))
        assert score(points, 2).split()[-3:] == [
            str(int(scale > t)) for t in (F(1,2), 1, 2)]
    broken = cells(lines, 4)
    broken[3][1] = None
    try:
        verify(lines, 4, broken)
    except AssertionError:
        pass
    else:
        raise AssertionError('lost supported bin')
    assert cells(lines[:5]+[[(4,1),(5,3)]], 4)[3] is None
    assert cells([[(0,1),(1,1)]]*6, 2)[3] is None
    assert cells([[(-1,1),(2,3)]]*3+[[(0,1),(1,1)]]*3, 2)[1] is None
    assert cells([[(0,0),(4,1)]]*5+[[(1,1),(3,2)]], 3)[3] is None
    assert score([[(0,0),(4,1)]]*3+[[(1,1),(3,2)]]*3, 4) == 'no_initial'
    assert score([[(0,0),(4,1)]]*3+[[(4,1),(5,2)]]*3, 4) == 'no_interval'
    assert score([[(0,1),(4,1)]]*6, 4) == 'no_relief'
    scattered = [[(0,0),(2,1),(4,2)]]*3 + [[(1,0),(3,2)]]*3
    assert score(scattered, 4) == 'no_relief'
    scattered = [[(0,0),(2,1),(3,2),(5,3)]]*3 + [[(1,0),(4,2)]]*3
    assert score(scattered, 4) == 'no_bin'
    data = report({j:lines for j in range(1,30) if j != 26}).splitlines()[2:]
    assert len(data) == 113 and data.count('count T26 missing') == 1
    assert sum(' partial ' in s for s in data) == 6
    assert sum(' unflagged ' in s for s in data) == 22
    assert parse(b'  0.0\t+.5e1\n\n-1 2\n-1 2') == [(0,5),(-1,2),(-1,2)]
    for raw in (b'', b'1', b'0 2 3', b'1/2 5', b'0 inf', b'2 NaN'):
        try:
            parse(raw)
        except ValueError:
            continue
        raise AssertionError('accepted malformed coordinates')

    assert constants('xTranslation2 = -2;\nyTranslation = 5;\nxTranslation1 = 3;') == (3,-2,5)
    labels = ['id,x mm,y mm'] + [f'T{i:02},-1,2' for i in range(1,30)]
    assert table('\n'.join(labels))[-1] == ('T29',-1,2)
    for fn, value in ((table, '\n'.join(labels[:-1])), (constants, 'yTranslation = 1;')):
        try:
            fn(value)
        except ValueError:
            continue
        raise AssertionError('malformed metadata accepted')


if __name__ == '__main__':
    controls()
    print('PASS 4096 interval combinations, coverage, translations, reflections and metadata')
