"""Retrospective direct check of the published first violation locations."""
from fractions import Fraction as Q
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'quantile-replay'))
from direct_query import constants,observer,symbol
from audit_branch import precise

report = (here/'Results.md').read_text()
assert 'record 0, key (3, 382, 1), cells 18627 and 1044718.' in report
assert 'record 0, key (3, 382), cells 18627 and 364122.' in report
note = (here/'FirstChanges.md').read_text()
rows = [line for line in note.splitlines() if line.startswith('|')][2:]
rates = constants(-3)
observe = observer(rates,[3820])
out = []
affected = []
for cell in [18627,364122,1044718]:
    endpoints = []
    for j in (cell,cell+1):
        pair = []
        for pulse in (Q(0),Q(1,15)):
            heat = Q(j,2**32-1)+pulse
            assert 0<heat<1
            value = symbol(*(precise(rates,heat,3820,k) for k in range(2)))
            assert observe(heat,None)==(value,)
            pair.append(value)
        out.append(f'| {j:,} | {pair[0]} | {pair[1]} |')
        endpoints.append(pair)
    affected.append(tuple(x!=y for x,y in zip(*endpoints)))
assert out==rows
assert affected==[(False,True),(True,False),(False,True)]
print('PASS six grid positions, two actions, direct high-precision and vectorized replay')
