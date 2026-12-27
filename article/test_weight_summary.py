"""Bind the three weighting rows in the short paper to the archived checks."""
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
paper = (ROOT/'article/ShortPaper.md').read_text()
section = paper.split('### Does the ranking depend on which storms count most?')[1].split('###')[0]


def table(file):
    block = (ROOT/'penalties'/file).read_text().split('```')[1].strip()
    return [r.split() for r in block.splitlines()]


folds = table('FoldMass.md')
margins = table('MassTolerance.md')
shared = table('SharedMass.md')
names = ['ice','byte_rough','byte_normal','continuous_rough','continuous_normal']
assert [r[0] for r in folds[1:]] == [r[0] for r in margins] == names
assert shared[0][:3]==['total','weak','strict']
total,weak,strict = map(int,shared[0][3:])
assert total==sum(n*(n-1) for n in (45,42,39,38))
assert f'searching {total:,} transfers' in section and f'Just {strict} could' in section
assert weak==strict
assert [r[1] for r in margins]==[r[1] for r in folds[1:]]
assert shared[-1][1:]==[r[-2] for r in margins]
assert f'{float(shared[-1][0])*100:.3f}% of total weight' in section
assert f'1/164, about {100/164:.3f}%' in section
labels = {'H':'Higher','L':'Lower'}
for label,source,col in [('Equal per pair',margins,1),('Equal per fold',folds[1:],2),
                         ('One transfer within a fold',margins,-2)]:
    row = [label]+[labels[r[col]] for r in source]
    assert section.count('| '+' | '.join(row)+' |')==1
for r in margins:
    for index in (1,-2):
        value = F(r[index+1])
        assert abs(value)>F(1,10**9) and (value>0)==(r[index]=='H')
print('PASS weighting summary, 15 directions and exact source counts')
