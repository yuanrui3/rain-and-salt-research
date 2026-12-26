"""Check reported results and prose against one another, independent of the solvers."""
from pathlib import Path
import re


def check(text,guide):
    tables = []
    for table in re.findall(r'(?m)(?:^\|.*\|\n)+',text):
        tables.append([[v.strip().replace(',','') for v in line.split('|')[1:-1]]
                       for line in table.splitlines()[2:]])
    counts,solo,joint = tables
    assert [row[0] for row in counts]==['−2','−3','−4']
    assert all(row[3:5]==['0','0'] for row in counts)
    sizes = [int(row[2]) for row in counts]
    assert all(int(row[1])>int(row[2]) for row in counts)
    assert counts[1][1:3]==['95333','86748']
    n = 1+sum(x-1 for x in sizes)
    assert n==int(joint[0][2]) and f'{n:,} classes' in text
    assert 'At 0 cuts' in text
    assert len(solo)==9 and len(joint)==3
    for r,(radius,informed,lo,sep,common,verdict) in enumerate(joint):
        assert int(radius)==r
        rows = solo[r*3:r*3+3]
        for i,(temp,rr,low,high) in enumerate(rows):
            assert temp==counts[i][0] and int(rr)==r
            # Each single-forecast cut changes one time. Its regular blocks
            # of at most 2r+1 paths always admit a center at radius r.
            assert int(low)==int(high)==(sizes[i]+2*r)//(2*r+1)
        assert int(informed)==max(int(row[-1]) for row in rows)
        assert int(informed)<=int(lo)==int(sep)<=int(common)
        assert verdict==('impossible' if int(lo)>45247 else 'feasible')
    assert int(joint[1][1])<=45247<int(joint[1][2])
    assert int(joint[2][4])<=45247
    for value in [joint[1][1],joint[1][2],joint[1][4],joint[2][4],
                  int(joint[1][2])-45247,int(joint[1][4])-int(joint[1][3])]:
        assert f'{int(value):,}' in guide


if __name__=='__main__':
    here = Path(__file__).resolve().parent
    text = (here/'Results.md').read_text()
    guide = (here/'README.md').read_text()
    check(text,guide)
    for old in ['48,963','51,574','86,748','243,032 classes','30,891','27,217']:
        assert old in text
        try:
            check(text.replace(old,'0',1),guide)
        except AssertionError:
            continue
        raise AssertionError('Altered table accepted')
    print('PASS forecast counts, budget interpretation and six corruptions')
