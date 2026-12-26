"""Mock category tables and synthetic rounding controls only."""
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from offset_codes_score import linear_bytes, summarize, report

assert list(linear_bytes(np.array([0.,.5,1.])))==[23,77,130]
codes = np.zeros((2,2,4,4),dtype=int)
codes[1,1,0,3] = 1
inside = np.array([True,True,False,False])
dry = np.array([True,False,False,False])
groups,peaks = summarize(codes,inside,dry,True)
assert groups==[(1,0,0,1),(1,0,0,0),(0,0,0,1)] and peaks==(0,0,0,1)
codes[1,1,0,3] = 2
with np.testing.assert_raises(AssertionError):
    summarize(codes,inside,dry,True)
codes[0,1,3,0] = 1
with np.testing.assert_raises(AssertionError):
    summarize(codes,inside,dry,False)

def fake(n):
    return ([(0,0,n,73-n),(0,0,0,30),(0,0,n,43-n)],(1,1,0,1))

for mismatch in (0,1):
    data = {('stamp first','neural'):(fake(37),fake(37),0,None),
            ('wash first','neural'):(fake(37),fake(37-mismatch),mismatch,None)}
    out = StringIO()
    with redirect_stdout(out):
        report(data)
    text = out.getvalue()
    assert text.count('comparison met')==1
    assert text.count('comparison missed')==mismatch
    assert text.count('## Independent evaluation')==mismatch
print('Rational bytes, subgroup totals, controls and independent verdict checks passed.')
