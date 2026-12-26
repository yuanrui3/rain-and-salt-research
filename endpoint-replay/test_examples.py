"""Exact scalar examples and the three-direction obstruction in the guide."""
from fractions import Fraction as Q
from itertools import combinations
from math import dist,sqrt
from pathlib import Path
from geodesic import unit,normal


def worst(prediction,values):
    return max(abs(x-prediction) for x in values)


guide = Path(__file__).with_name('README.md').read_text()
# The later measured comparison has its own validator in check_display_text.
examples = guide.split('## Why the displayed surface can lose the history',1)[1]
examples = examples.split('## What the smaller peak costs',1)[0]
rows = [[k.strip() for k in line[1:-1].split('|')] for line in examples.splitlines()
        if line.startswith('| ') and '0.' in line]
traces = [tuple(map(Q,row[1:])) for row in rows[:3]]
predicted = tuple(map(Q,rows[3][1:]))
columns = list(zip(*traces,strict=True))
assert predicted not in traces
assert predicted==tuple((x+z)/2 for x,y,z in columns)
for v in [*traces,predicted]:
    assert max(worst(x,col) for x,col in zip(v,columns,strict=True))==(Q(3,10) if v==predicted else Q(6,10))
for trace,midpoint,peak,best in rows[4:]:
    values = list(map(Q,trace.split(', ')))
    assert Q(midpoint)==(values[0]+values[-1])/2
    assert Q(peak)==worst(Q(midpoint),values)
    assert Q(best)==(max(values)-min(values))/2
assert len(rows)==6
axes = [(1.,0.,0.),(0.,1.,0.),(0.,0.,1.)]
pair = sqrt(2-sqrt(2))
triple = sqrt(2-2/sqrt(3))
assert pair<triple
for x,y in combinations(axes,2):
    assert abs(normal(x,y)[1]-pair)<1e-14
for x in axes:
    assert abs(dist(unit((1.,1.,1.)),x)-triple)<1e-14
print('PASS synthetic guide, repeated changes and three-direction obstruction')
