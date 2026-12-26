"""Decision and aggregate controls on invented metrics only."""
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch
import normal_cells_score as s

def row(e,h):
    return (1,32640,e,h,0)


a = [row(.005,.003)]*16
better = row(.004,.003)
worse = row(.004,.004)
flat = row(.005,.001)
assert s.compare(a,[better]*8+[worse]*4+[flat]*4)==(12,12,8)
assert s.compare([row(s.TOL,0)]*16,[row(0,s.TOL)]*16)==(0,16,0)
assert s.compare([row(2*s.TOL,0)]*16,[row(0,s.TOL)]*16)==(16,16,16)
for count,word in ((8,'missed'),(9,'met')):
    b = [better]*count+[worse]*(16-count)
    out = StringIO()
    with patch.object(s,'score',return_value={'A':a,'B':b}),redirect_stdout(out):
        s.report()
    assert f'B {word} the primary criterion ({count} of 16 neural sites)' in out.getvalue()
    assert f'| neural | 16 | {count} | {count} |' in out.getvalue()
assert '3.000000 / 3.500000 / 4.000000' in s.summarize([better,worse]*8)
assert s.summarize(a).endswith('16 | 522240 | 16')
print('Tolerance endpoints, paired decision, medians and report checks passed.')

from normal_cells_audit import measure as alternative
from normal_cells import measure
import numpy as np
t = np.linspace(-.025,.025,121)
rays = np.stack((np.sin(t),0*t,np.cos(t)),axis=1)
for key in ('A','B'):
    np.testing.assert_allclose(alternative(rays,key),measure(rays,key),rtol=0,atol=1e-11)
print('Half-angle and integer-ratio checks passed on invented rays.')
