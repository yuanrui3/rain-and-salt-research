"""Validate the arc archive, including the bend-invariant linear control."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path

lines = Path(__file__).with_name('arc.txt').read_text().splitlines()[1:]
table = []
control = {}
keys = product(('2','10'),('reference','neural'),('90','0'),('121','391','512'))
for line,key in zip(lines,keys,strict=True):
    fields = line.split()
    assert tuple(fields[:4])==key
    u,o,g,l,d = map(D,fields[4:])
    assert abs(u-o-g)<D('2e-16') and abs(g-l-d)<D('2e-16')
    assert g>D('1e-12') and min(u,o)>=0
    k = key[:2]+key[3:]
    assert abs(control.setdefault(k,l)-l)<D('1e-15')
    table.append('| '+' | '.join([*key,*[f'{x*10**6:.3f}' for x in (u,o,g,l,d)]])+' |')
assert table[6].endswith('43.419 | 56.838 | -13.419 |')
print("""# Clamping reduced the average gain on the bent patch

The [primary test](ArcPlan.md) passed for both materials. For neural predictions on the 121 two-second collisions, the advantage of keeping the weather-order bit fell from 56.838 to 43.419 millionths of squared response error when we clamped the cosine at each endpoint on the 90° bend. The gain stayed positive on average. Individual lamp angles may behave differently.

A directional lamp sweeps from one horizon to the other. The linear control permits negative contributions. Clamping sets them to zero before subtracting the parked response from the idling response. In the linear control the half-circle average of a squared projection is invariant to rotations in the sweep plane. Clamping breaks that symmetry.

All loss and gain columns are in millionths. Uniform and ordered are clamped losses. Gain equals uniform minus ordered, and change equals clamped gain minus linear gain. The 391 other nights and 121 collisions form the 512 synthetic training pairs.

| Seconds | Prediction | Bend ° | Nights | Uniform | Ordered | Gain | Linear gain | Change |
|---|---|---:|---:|---:|---:|---:|---:|---:|""")
print(*table,sep='\n')
print("""
The [scorer](arc_score.py) integrates each signed response error after splitting at cosine zeros and checks selected cases by direct quadrature. See the [unscaled scores](arc.txt). Analytic targets and the same fitted states are used throughout. The calculation omits occlusion, geometric visibility, specular reflection and camera processing. It cannot establish a perceptible image improvement.""")
