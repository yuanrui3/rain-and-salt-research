"""Check rounded spectra and derive the table in millionths."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path

rows = Path(__file__).with_name('directional.txt').read_text().splitlines()[1:]
keys = product(('2','10'),('reference','neural'),('121','391','512'))
table = []
for line,key in zip(rows,keys,strict=True):
    fields = line.split()
    assert tuple(fields[:3])==key
    a,b,c,t = map(D,fields[3:])
    assert D('1e-12')<a<=b<=c and abs(a+b+c-t)<D('2e-16')
    table.append('| '+' | '.join([*key,*[f'{x*1000000:.3f}' for x in (a,b,c,t)]])+' |')
assert '0.822' in table[0] and '0.810' in table[3]
print("""# The order flag reduced average squared error in every fixed normal projection

The [primary test](DirectionalPlan.md) passed. Among the 121 two-second collisions, the smallest gain was 0.822 millionths with the analytic material and 0.810 millionths with the neural material. Even the least favourable common direction gave a positive gain. No group showed a reversal.

Each site contributes the error in the change of its normal from parking to idling. Project that vector onto one unit direction shared across sites and histories in local tangent coordinates. The difference in mean squared errors between the frost-only and order-aware forecasts is a quadratic form. Its smallest and largest eigenvalues give the extremes over all such directions. The trace measures the gain in mean squared vector distance.

All values below are multiplied by one million. Reference denotes analytic predictions. Targets are always analytic.

| Seconds | Material | Nights | Minimum | Middle | Maximum | Trace |
|---|---|---:|---:|---:|---:|---:|""")
print(*table,sep='\n')
print("""
The 391 other nights and 121 collisions form the full 512. Both replays reuse the same synthetic training pairs. The [calculation](directional.py) checks every eigenvalue by projecting the original responses and reproduces the archived neural mean distances. See the [unscaled spectra](directional.txt).

This result allows individual nights or sites to get worse. A fixed local direction also differs from a world-space light shining across a curved object. Shadows, clamping, and visible image differences were outside the test.""")
