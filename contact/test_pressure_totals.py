"""Independent arithmetic on published aggregates, using no trajectory logs."""
from fractions import Fraction as Q
from pathlib import Path
from math import ceil
from itertools import product

root = Path(__file__).resolve().parent
paper = (root/'PilotResults.md').read_text()
plan = (root/'PilotPlan.md').read_text()
for phrase in ('843 loaded intervals','4.706707 N s','70.237 kPa','209.903 µm',
               '6,752 manifold point records','No tile reached the 2 mm cap'):
    assert phrase in paper
for phrase in ('1e-5 N','−1e-6 N','0.0016 m²','dt = 0.001 s','1e-7 × max(0, pressure − 1000)'):
    assert phrase in plan
n = 843
A,dt = Q('0.0016'),Q('0.001')
I,H,peak = Q('4.706707'),Q('209.903'),Q('70237')
yield_pa = 1000
gain = Q('1e-7')*dt*10**6
deficit = H/gain+n*yield_pa-I/(A*dt)
assert deficit==Q('338.125')
unloaded = (-6752*Q('1e-6')*dt,(4000-n)*Q('1e-5')*dt)
bounds = []
for depth,impulse,off in product((H-Q('.001'),H+Q('.001')),
                                  (I-Q('.000001'),I+Q('.000001')),unloaded):
    bounds.append(depth/gain+n*yield_pa-(impulse-off)/(dt*A))
assert min(bounds)==Q('323.28') and max(bounds)==Q('368.48125')
strong = ceil((H-Q('.001'))/(gain*(peak+1-yield_pa)))
assert strong==31 and n-strong==812
for k in range(1,n-strong+1):
    weak = yield_pa-deficit/k
    remaining = n-k-1
    above = yield_pa+(H/gain-peak+yield_pa)/remaining
    parts = [(k,weak),(1,peak),(remaining,above)]
    assert weak<yield_pa<above<=peak
    assert min(p*A for _,p in parts)>Q('1e-5')
    assert sum(m for m,p in parts)==n
    assert sum(m for m,p in parts if p<yield_pa)==k
    assert sum(m*p*dt*A for m,p in parts)==I
    assert sum(m*gain*max(p-yield_pa,0) for m,p in parts)==H<2000
    assert max(p for _,p in parts)==peak
note = (root/'PressureTotals.md').read_text()
assert '323.28 and 368.48125' in note and '1 through 812' in note
print('PASS eight perturbation corners and 812 aggregate-compatible pressure counts')
