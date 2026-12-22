"""Check archive identities and print spatial results."""
from pathlib import Path
from math import asin, degrees, floor
from itertools import product

rows = Path(__file__).with_name('site.txt').read_text().splitlines()[1:]
table = []
for line,key in zip(rows,product(('2','10'),('reference','neural'),('121','391','512')),strict=True):
    fields = line.split()
    assert tuple(fields[:3])==key
    assert sum(map(int,fields[3:7]))==int(key[2])
    g,f,c,r = map(float,fields[7:11])
    assert g<=f<=c and f>1e-12
    assert floor(1000*degrees(asin((c-1e-12)/r)))/1000==float(fields[-1])
    verdict = 'reversal' if g < -1e-12 else 'unresolved'
    assert g<=1e-12
    if key[2]=='121':
        assert verdict=='reversal'
    table.append('| '+' | '.join([*key,'/'.join(fields[3:7]),
        *[f'{v:.4e}' if abs(v)>1e-12 else 'within tolerance' for v in (g,f,c)],*fields[-2:],verdict])+' |')
assert rows[0].split()[-2:]==['25','0.226']
assert rows[3].split()[-2:]==['224','0.223']
print("""# The order advantage depends on how projection directions vary

**The primary test failed for both materials.** On the 121 two-second collisions, choosing one axis per surface preserved the advantage of storing the weather order. Allowing a separate axis at each registered site reversed it. Of 256 sites, 25 admitted a negative direction with analytic predictions and 224 with neural predictions. Each axis stays fixed across nights and actions.

The table reports minimum gains in mean squared projected normal-response error. A negative gain favours the frost-only forecast. The three minima allow one axis per site, per surface or for the whole group. Counts give nights on each of four surfaces. Negative counts sites with minima below −10⁻¹². Degrees give a sufficient open radius around a common axis, rounded down. They do not estimate the angle needed to cause a reversal.

| Seconds | Material | Nights | Counts | Site | Surface | Common | Negative | Degrees | Site test |
|---|---|---:|---|---:|---:|---:|---:|---:|---|""")
print(*table,sep='\n')
print("""
Why do some analytic minima nearly vanish? At a fixed site, the [analytic slope](../materials/ice.py) scales one fixed two-dimensional vector. Normalization keeps the normal in the plane spanned by that vector and the vertical. A horizontal axis perpendicular to the slope gives zero projected error for either analytic prediction. Consequently the analytic site minimum cannot be strictly positive in exact arithmetic. This explanation follows inspection of the results.

Component clipping could break this argument. Here the slope multiplier is at most 1.38. Multiplying that bound by the sum of absolute wave coefficients weighted by the absolute direction components bounds the horizontal components by 1.132 and 1.064, both below the clipping threshold of 1.5. A [separate audit](audit_site.py) verifies perpendicularity at the simulated and fitted endpoints. It also recovers all 12 negative-site counts using shifted leading principal minors instead of eigenvalues.

The [protocol](SitePlan.md) allows discontinuous axes selected from the same synthetic training pairs. These extrema do not show a visible reversal under real lighting. The [scorer](site_score.py) checks minimizing projections directly and reconstructs the [common spectra](directional.txt). The [archive](site.txt) includes spectral ranges.""")
