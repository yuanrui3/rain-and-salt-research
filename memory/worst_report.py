from decimal import Decimal as D
from pathlib import Path
from itertools import product

root = Path(__file__).resolve().parent
def rows(name):
    return (root/name).read_text().splitlines()[1:]

keys = product(('2','10'),('reference','neural'),('90','0'),('121','391','512'))
table = []
for key,line,old in zip(keys,rows('worst_lamp.txt'),rows('arc.txt'),strict=True):
    row = line.split()
    assert tuple(row[:4])==key==tuple(old.split()[:4])
    low,t,avg = map(D,row[4:7])
    assert abs(avg-D(old.split()[6]))<D('1e-12')
    assert abs(t)<=90 and D('1e-12')<low<=avg and row[-1]=='positive'
    table.append('| '+' | '.join([*key,f'{low*10**6:.3f}',f'{t:.3f}',f'{avg*10**6:.3f}',row[-1]])+' |')
assert '22.413 | -2.994 | 43.419' in table[6]
print("""# A fixed lamp did not reverse the order advantage on this arc

On the 121 two-second collisions at a 90° bend, the smallest neural gain was 22.413 millionths of squared response error near −2.994°. The arc average was 43.419 millionths. Both analytic and neural predictions passed the [primary test](WorstLampPlan.md). The gain stayed positive across the arc in all 24 comparisons.

The gain subtracts the ordered forecast's mean squared error from the frost-only forecast's error. Each lamp angle applies to all histories and sites within the group. Minimum and mean are in millionths. The angle is a rounded numerical witness.

| Seconds | Material | Bend ° | Nights | Minimum | Angle ° | Mean | Decision |
|---|---|---:|---:|---:|---:|---:|---|""")
print(*table,sep='\n')
print("""
The [continuous search](lamp_events.py) splits the arc at clamping events and tests interval boundaries and stationary minima. The [scorer](worst_lamp.py) checks the unrounded witness and five fixed angles directly and matches [earlier means](arc.txt). See the [scores](worst_lamp.txt).

These are floating-point results on synthetic training pairs. The 121 collisions and 391 remaining nights comprise the same 512 pairs. The lamp moves in one plane on two fixed shapes. The test omits occlusion, specular reflection and camera processing. It does not establish a gain on every night or under arbitrary illumination.""")
