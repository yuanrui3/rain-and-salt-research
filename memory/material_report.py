"""Recheck the rounded archive and render all six rows."""
from pathlib import Path
from decimal import Decimal as D

data = Path(__file__).with_name('material_order.txt').read_text().splitlines()[1:]
assert len(data)==6
table = []
for j,line in enumerate(data):
    step,count,a,u,o,l,n,g,w = line.split()
    assert int(step)==(2,10)[j//3] and int(count)==(121,391,512)[j%3]
    assert abs(D(a)-D(u)-D(o)-D(l))<=D('2e-9')
    assert 0<D(l)<=D(n) and 0<=int(g)<=int(w)<=int(count)
    if j%3==2:
        for k in (7,8):
            assert sum(int(data[t].split()[k]) for t in (j-2,j-1))==int(line.split()[k])
    table.append('| '+' | '.join(line.split())+' |')
assert data[0].split()[5:] == ['0.089631321','0.091431108','67','67']
print("""# The order advantage survived the material change

On the 121 two-second collisions, saving one weather-order bit lowered the mean joint error by 0.09143 with neural roughness. Even after allowing both forecasts to move against the ordered model by their full measured material differences, the advantage was at least 0.08963. This passes the [primary test](MaterialOrderPlan.md). The ordered forecast improved only 67 of these 121 nights.

Each gain is the frost-only code's error minus the ordered code's error. Each night contributes the larger error across two weather histories. U and O measure how much the material change could move each loss. Subtract both from the analytic gain to obtain the lower bound. The last two columns count nights with a positive bound and a positive measured neural gain respectively, using the specified tolerance.

| Seconds | Nights | Analytic gain | U | O | Lower bound | Neural gain | Guaranteed | Observed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|""")
print(*table,sep='\n')
print("""
Within each replay the rows cover collisions, other nights and all nights. The replays share the same synthetic training histories. The [calculation](material_order.py) checks the [archive](order.txt) and [earlier neural scores](../forecast/results.txt). The [new scores](material_order.txt) use frozen fitted endpoints, analytic targets and one neural material. The budgets require evaluating both materials. They provide no guarantee for unseen histories, different networks, surface normals or visible differences.""")
