"""Test the manuscript against finite-grid and heat-return evidence."""
from pathlib import Path
from math import log

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    return [s.split() for s in (ROOT/(name+'.txt')).read_text().splitlines()]


def facts():
    alignment = rows('heat-gap/heat-alignment')[1:]
    for t in (2,2.5):
        a,b = [list(map(float,r[4:])) for r in alignment if r[0]!='exact' and float(r[3])==t]
        assert a[0]==b[0] and a[1]!=b[1] and a[3]==b[3]
        if t>2:
            assert min(a+b)>=0 and a[3]==0
    yield 'identical thickness contrasts at both event boundaries'
    cool = rows('heat-gap/heat-return')[1:]
    for mode,x,y in [('continuous',log(5/3),log(17/9)),('implicit',2/3,8/9)]:
        actual = [list(map(float,r[1:])) for r in cool if r[0]==mode]
        assert len(actual)==9
        for t,left,right,diff in actual:
            assert abs(diff-min(max(t-x,0),y-x))<2e-9
            assert abs(right-left-diff)<2e-9
    yield 'diverged after log(5/3) scaled time units'
    timing = rows('staf/rank-time')[1:]
    scores = {(int(a),int(b)):int(count) for a,b,name,count,*_ in timing
              if name=='six' and a.isdigit()}
    assert len(scores)==25 and scores[120,120]==0
    yield f'At 225 seconds, {scores[225,225]} pairs could match'
    repair = rows('staf/rank-repair')
    transfers = [r for r in repair if r[0]=='transfer']
    assert len(transfers)==9 and all(int(r[-2])>0 for r in transfers)
    assert int(transfers[0][-2])==sum(scores.values())
    yield 'none of the nine shortest central records retained separation'
    assert repair[repair.index(['extension'])+2]==['size','1','count','2','first','54']
    assert [int(r[1]) for r in repair if r[0]=='size']==[6,1,7,5,1,7,5,1]
    yield f'Adding a seventh byte](staf/RankRepair.md) to the first design restored it in all {len(scores)*96**2:,} comparisons'
    yield 'The extra position was selected on that grid.'


if __name__=='__main__':
    paper = (ROOT/'PAPER.md').read_text()
    for fact in facts():
        assert fact in paper,fact
    print('PASS event boundaries, return curves and timing-grid statements')
