"""Check strict patterns, crop counts, map cells and linked text."""
from pathlib import Path

import numpy as np

from verify import check, table
from test_figure import decode
from detail import crop
from corners import area
from study import active_fields
from figure import atlas

HERE = Path(__file__).resolve().parent


def validate(report, paper, scores):
    origin,records = check(scores)
    assert origin == '++++'
    assert table(records) in report
    known = {word:values for (d,name,word),values in records.items()
             if d == 12 and name == 'both_times'}
    assert len(known) == 16
    excluded = {word for word,values in known.items() if values[-1]=='absent'}
    assert excluded == {word for word in known if word.endswith('+') and word!='++++'}
    assert sum(v[-1]=='present' for v in known.values()) == 9
    assert all(v[3:5] == (0,39832) for v in known.values())
    assert known['----'][:3] == (18584994,18599461,67108864)
    assert known['++++'][:3] == (3131,3457,67108864)
    for phrase in ('nine occurred and seven were impossible', '39,832 cells',
                   '3,131 cells', '326 additional cells', '67,108,864 cells'):
        assert phrase in report
    for phrase in ('27.693% to 27.716%', '0.004% to 0.006%', 'nine of the 16'):
        assert phrase in paper


def images(fields):
    maps = decode((HERE/'alignment.svg').read_text())
    np.testing.assert_array_equal(maps,atlas(fields))
    detail = (HERE/'detail.svg').read_text()
    assert '3,131 cells' in detail and '326 additional cells' in detail
    # The central crop is the same region after four halvings towards
    # the origin on each of the four quadrants.
    small = crop(fields)
    for grid,region in zip(fields,small,strict=True):
        for x,y in region:
            a,b,c,d = grid[0,0],grid[x,0],grid[0,y],grid[x,y]
            for _ in range(4):
                a,b,c,d = 4*a,2*(a+b),2*(a+c),a+b+c+d
            assert d == region[x,y]
    counts = area(small,8)
    assert counts['++++'] == 3131
    assert sum(n for word,n in counts.items() if set(word)<=set('+?')) == 3457
    decoded = decode(detail,((91,76),))
    np.testing.assert_array_equal(decoded[0],atlas(small)[2])


def run():
    paper = HERE.parent/'PAPER.md'
    if not paper.exists():
        paper = HERE.parent/'Manuscript.md'
    texts = [(HERE/'Results.md').read_text(),paper.read_text(),(HERE/'results.txt').read_text()]
    validate(*texts)
    for i,a,b in ((0,'39,832','39,831'),(0,'3,131','3,130'),(1,'27.693%','27.694%'),
                  (2,'origin ++++','origin +++-'),(2,'18584994','18584993')):
        bad = texts.copy()
        bad[i] = bad[i].replace(a,b,1)
        assert bad != texts
        try:
            validate(*bad)
        except AssertionError:
            continue
        raise AssertionError('altered record accepted')
    images(active_fields())
    print('PASS controls, joint patterns, crop, plots and five rejected alterations')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
