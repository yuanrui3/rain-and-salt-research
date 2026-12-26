"""Only invented integer tables and mock reports."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from action_probe_score import horizons, report, summarize

for n in range(1,7):
    for t in product(range(2),repeat=n+1):
        if len(set(t))>1:
            horizons(t)
assert horizons((0,0,0,1))==(2,1)
assert horizons((0,1,1,1,0,1))==(1,2)
try:
    horizons((2,2))
except ValueError:
    pass
else:
    raise AssertionError('Accepted constant')
for k,word in [(8,'missed'),(9,'met')]:
    rows = [(1,1)]*k+[(0,3)]*3+[(2,1)]*(13-k)
    assert summarize(rows)[:3]==(13-k,k,3)
    out = StringIO()
    with redirect_stdout(out):
        report({('neural',8):rows})
    assert f'predict S {word} the eight-bit neural criterion ({k} exact' in out.getvalue()
    assert '| neural | 8 | 15 | 2 | 1 | -1 |' in out.getvalue()
assert summarize([(1,0)]*8+[(0,2)]*8)[-1]=='-1 / 0.5 / 2'
print('Both horizon orders, constants, paired medians and thresholds passed.')

from action_probe_audit import verify
out = StringIO()
with redirect_stdout(out):
    report({(m,b):rows for m in ('neural','analytic','base') for b in (8,12)})
text = out.getvalue()
verify(text)
for old,new in [('15 | 2 | 1 | -1','14 | 2 | 1 | -1'),('predict S met','predict S missed'),
                ('| 2 | 1 | -1 |','| 2 | 1 | 1 |'),('4 | 9 | 3','3 | 9 | 4')]:
    assert old in text
    try:
        verify(text.replace(old,new,1))
    except AssertionError:
        continue
    raise AssertionError('Accepted altered report')
print('Four altered reports rejected.')
