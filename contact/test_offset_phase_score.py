"""No fitted fields. Compare interval interiors to direct floors on invented inputs."""
from contextlib import redirect_stdout
from io import StringIO
from fractions import Fraction as Q
import numpy as np
from offset_phase_score import profile, at, measure, report

mask = np.ones(5,dtype=bool)
fake = np.random.default_rng(1981).uniform(-1,1,(2,2,5,4))
fake[...,3] = abs(fake[...,3])
fake[1,1,0] = [0,1,-1,.5]
spans,values = profile(fake,mask,False)
for l,r,n in spans:
    assert at(values,l,mask)==at(values,(l+r)/2,mask)==n
rows = {}
for evaluator,p in [('Primary',Q(9,10)),('Independent',Q(9,10)-Q(1,10**12))]:
    stats = measure([(0,p,37),(p,1,36)])
    assert stats==(36,37,37,p)
    rows[evaluator,'neural'] = ([stats,stats],p,(p,1))
out = StringIO()
with redirect_stdout(out):
    report(rows)
assert 'Primary neural evaluation met' in out.getvalue()
assert 'Independent neural evaluation missed' in out.getvalue()
print('Invented fields, every endpoint and midpoint, and unrounded verdicts passed.')
