"""Check the material summary against the decoded payload and replay records."""
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    return [s.split() for s in (ROOT/'texture'/path).read_text().splitlines()]


def verify(text):
    block = rows('results.txt')
    sizes = {name:int(pad) for name,raw,pad in block[1:6]}
    assert sizes['centred']==sizes['anchored']==sizes['offset']==73896
    data = rows('replay.txt')
    for key,label in [('full','Sixteen maps'),('offset','Three directions from clear')]:
        r, = [r for r in data if r[:4]==['2','normal','mean',key]]
        e,i = [D(u)*10**6 for u in r[4:6]]
        row = f'| {label} | {sizes[key]:,} | {e:.4f} | {i:.4f} |'
        assert text.splitlines().count(row)==1
    decision, = [r[3:] for r in data if r[:3]==['counts','2','normal']]
    assert decision==['7','6','5','no_reversal']
    assert 'Only five tiles met both inequalities.' in text
    assert 'The comparison failed that criterion.' in text
    offset = rows('offsets.txt')
    items = [r for r in offset if r[:2]==['decision','sites'] and r[2]!='all']
    assert len(items)==16 and sum(int(r[-1]) for r in items)==3
    assert ['decision','sites','all','all','8','8','8','1'] in offset
    assert 'only three positions also met the seven-tile requirement' in text
    assert 'before comparing the two methods gave eight supporting tiles' in text
    assert '[Two constructed examples](texture/Averaging.md)' in text


if __name__=='__main__':
    paper = ROOT/'PAPER.md'
    text = (paper if paper.exists() else ROOT/'Manuscript.md').read_text()
    verify(text)
    for a,b in [('2.7243','2.7244'),('73,896','73,800'),('Only five tiles','Only seven tiles'),
                ('only three positions','only eight positions')]:
        try:
            verify(text.replace(a,b))
        except AssertionError:
            continue
        raise AssertionError('accepted changed text')
    print('PASS material table, two decisions and four manuscript corruptions')
