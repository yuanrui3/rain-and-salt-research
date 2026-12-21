"""Protect the negative primary finding and distinguish the local signs."""
from collections import Counter
from circle_table import HERE,PRIMARY,read,tables,EPS


def check(data,text,paper):
    counts,values,decision,marks = data[PRIMARY]
    assert decision=='pooled' and counts==(30,0,0,30,0)
    assert marks.count('U')==30
    k,e,r,p,l,lo,hi,actual = values
    assert p>l>hi>actual>lo and p < -EPS
    for x in (k/221,p-k/221,p,l,hi,actual):
        assert f'{x*1e6:+.5f}'.replace('-','−') in text
    assert [s for s in text.splitlines() if s.startswith('|')]==[s for s in tables(data) if s]
    assert 'primary hypothesis failed' in text
    assert '16 improvements and 14 reversals' in text
    for t,total,improved in ((2,24,0),(3,12,12),(7,12,12),(8,24,24),(14,24,12)):
        rows = [v for key,v in data.items() if key[-1]==t]
        assert len(rows)==total
        assert Counter(v[2] for v in rows)==Counter(pooled=improved,none=total-improved)
        for n,v,d,s in rows:
            assert n[2]==n[4]==0
            assert v[-1]<-EPS if d=='pooled' else v[-1]==0
    for phrase in ('all 60 improvements','36 ties','30 individually ambiguous sites'):
        assert phrase in text
    assert 'all 60 improvements' in paper and 'none of the 30' in paper
    group, = [s for s in (HERE/'pole.txt').read_text().splitlines()
              if s.startswith('part analytic Commit Early 8 omission ')]
    assert group.split()[6:11]==['30','16','0','14','14']


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    data = read((HERE/'circle.txt').read_text().splitlines())
    text = (HERE/'CircleResults.md').read_text()
    path = HERE.parent/'PAPER.md'
    if not path.exists():
        path = HERE.parent/'Manuscript.md'
    paper, = [s for s in path.read_text().splitlines() if '(hodge/CircleResults.md)' in s]
    check(data,text,paper)
    for token in ('hypothesis failed','+0.19173','−0.82785','−0.68876','16 improvements',
                  '60 improvements','36 ties','30 individually','3/30'):
        try:
            check(data,text.replace(token,'?'),paper)
        except AssertionError:
            continue
        raise AssertionError('undetected report edit')
    print('PASS bounds, local signs, manuscript, two tables and nine rejected edits')
