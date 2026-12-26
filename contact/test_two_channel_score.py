"""Invented controls only."""
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from two_channel import measure
from two_channel_score import count, delta, report
from two_channel_audit import independent

for limit in (1e-4,1e-10):
    larger = np.nextafter(limit,np.inf)
    assert count([(limit,limit)]*14+[(larger,0),(0,larger)],limit)==(15,15,14)
for n,word in ((14,'missed'),(15,'met')):
    rows = [(0.,0.,0,0,1.,0,0)]*n+[(.001,0.,-1,1,.8,1,2)]*(16-n)
    out = StringIO()
    with redirect_stdout(out):
        report(dict(neural=rows,analytic=rows))
    assert f'C {word} the primary criterion ({n} of 16 neural sites)' in out.getvalue()
    assert '| 0.800000000000 | 2 | 1 |' in out.getvalue()
b = (2,1,.01,.02,0.)
for c in [(3,1,.01,.02,0.),(2,0,.01,.02,0.),(2,1,.01,.019,0.),(2,1,.01,.02,.001)]:
    with np.testing.assert_raises(AssertionError):
        delta(b,c+(0,0),.9)
t = np.linspace(0,np.pi/2,256)
for phi in (0.,np.pi/4,2.9):
    rays = np.column_stack((np.sin(t)*np.cos(phi),np.sin(t)*np.sin(phi),np.cos(t)))
    np.testing.assert_allclose(independent(rays),measure(rays),atol=1e-11,rtol=0)
print('Thresholds, report decisions, coarsening checks and invented arcs passed.')

# Exercise the report parser with substituted shader tables and no disk output.
from unittest.mock import patch
from normal_cells import measure as signed
from two_channel_audit import verify
records = np.column_stack((rays,np.ones(len(rays))))
grid = np.repeat(records[None,:,:],16,axis=0)
sample = delta(signed(rays,'B'),measure(rays),float(min(rays[:,2])))
out = StringIO()
with redirect_stdout(out):
    report(dict(neural=[sample]*16,analytic=[sample]*16))
text = out.getvalue()
with patch('joint_score.tables',return_value=(grid,grid)):
    with patch('two_channel_audit.Path.read_text',return_value=text):
        verify()
    corrupted = text.replace('| analytic | 15 |','| analytic | 14 |')
    assert corrupted!=text
    with patch('two_channel_audit.Path.read_text',return_value=corrupted):
        with np.testing.assert_raises(AssertionError):
            verify()
print('Invented report accepted and duplicated site rejected.')
