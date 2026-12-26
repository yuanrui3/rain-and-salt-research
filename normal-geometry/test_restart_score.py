"""Invented packed rows only. No warm or cold simulation."""
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from restart_score import checked,report,scalar_codes,difference

path = np.array([[1.,0.],[0.,0.],[-.001,.1],[-.1,.1],[-1.,.5]])
codes,times = checked(path)
assert times==(20,30,40)
assert scalar_codes(-10.,1.)==(255,255,217,55705)
assert difference(20,30)==-10 and difference(None,30) is None
short = path[:2]
limited = checked(short)
assert limited[1]==(None,None,None)
record = (short,*limited,None)
text = StringIO()
with redirect_stdout(text):
    report([('Invented',[record]*3)])
assert 'censored' in text.getvalue() and 'No timing bound' in text.getvalue()
print('Invented threshold ordering, reset error and censoring passed.')

from restart_audit import row,D
for values,expected in zip(path,codes,strict=True):
    assert row(*(D(str(x)) for x in values))==tuple(expected)
