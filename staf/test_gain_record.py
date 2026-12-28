"""Check calibration claims against independent witnesses and design sizes."""
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(name):
    return [s.split() for s in (HERE/('rank-'+name+'.txt')).read_text().splitlines()]


def main():
    frontier = rows('frontier')[1:]
    checked = rows('frontier-check')
    assert [r[1:4] for r in frontier]==[r[:3] for r in checked]
    assert [r[3] for r in frontier]==['7','8','9','10','11','12','impossible']
    gain = rows('gain')
    assert gain[5][1]==gain[6][1]==frontier[1][0]
    assert gain[5][3]=='open' and frontier[1][2]=='after'
    assert all(r[2]=='at' for r in frontier[2:])
    budget = rows('budget')
    for r,s in zip(budget[::2],budget[1::2],strict=True):
        radius = F(int(r[1]),10**6)
        active = [v for v in frontier if F(v[0])<radius or F(v[0])==radius and v[2]=='at']
        assert active[-1][3]==(s[1] if s[0]=='minimum' else 'impossible')
    assert [r[-1] for r in budget[::2]]==['18','0','0','0']
    assert [r[3] for r in budget[1:6:2]]==['18','30','108']
    failed = budget[-1]
    assert len(failed)==70 and failed[0]=='impossible'
    assert F(failed[1])-1==F(frontier[-1][0])
    assert failed[2]!=failed[3] and int(failed[4])//6==int(failed[5])//6==7
    doc = (HERE/'RankFrontier.md').read_text()
    for r in frontier[1:]:
        assert f'| {float(F(r[0])*10**6):.6f} |' in doc
    text = (HERE.parent/'PAPER.md').read_text()
    for phrase in ('All 18 seven-byte designs failed','minimum rose to eight bytes',
                   'ten at 500 parts per million',f'approximately {float(F(failed[1])):.6f}',
                   'same surface could agree on all 64 readings','different sampled times'):
        assert phrase in text,phrase
    print('PASS calibration boundaries, design sizes and common observation context')


if __name__=='__main__':
    main()
