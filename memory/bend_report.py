"""Recheck the archive and round continuous bounds outward."""
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
from itertools import product
from pathlib import Path

lines = Path(__file__).with_name('bend.txt').read_text().splitlines()[1:]
table = []
for line,key in zip(lines,product(('2','10'),('reference','neural'),('121','391','512')),strict=True):
    row = line.split()
    assert tuple(row[:3])==key
    angle,flat,allow,lo,hi = map(D,row[3:])
    assert abs(angle)<=180 and angle*256%180==0
    assert D('1e-12')<lo<=hi<=flat
    assert abs(hi-lo-allow-D('2e-14'))<D('2e-18')
    lower = lo.quantize(D('1e-11'),rounding=ROUND_FLOOR)
    upper = hi.quantize(D('1e-11'),rounding=ROUND_CEILING)
    table.append('| '+' | '.join([*row[:4],f'{flat:.5E}',f'{allow:.5E}',
                                  f'{lower:E}',f'{upper:E}'])+' |')
print("""# The order advantage survived cylindrical bending

The [primary test](BendPlan.md) passed for both materials. Across the entire range of bends from −180° to 180°, the gain in mean squared projected normal-response error stayed positive for every shared world axis. The earlier [site-specific reversal](SiteResults.md) allowed each sample to choose its own axis. The cylindrical patch ties those choices together through its tangent frames.

For the 121 two-second collisions, even the neural material retained a minimum gain above 7.92 × 10⁻⁷. This is a difference in squared error, with no established visual threshold.

The angle is the first minimizing grid sample. The lower and upper endpoints enclose the minimum gain over continuous bends and all axes. The allowance covers interpolation between adjacent samples.

| Seconds | Material | Nights | Grid angle ° | Flat | Allowance | Lower | Upper |
|---|---|---:|---:|---:|---:|---:|---:|""")
assert D(lines[3].split()[6])>D('7.92e-7')
print(*table,sep='\n')
print("""
The 121 collisions and 391 remaining nights form the full 512 synthetic training pairs. Replays share those pairs. The [scorer](bend_score.py) checks trace invariance, earlier flat and site values and direct projections at each grid minimum. See the [archive](bend.txt). Bounds use floating-point arithmetic. The test covers aligned cylindrical patches and linear projections. Arbitrary curved surfaces, shadows and appearance in rendered images remain untested.""")
