"""Invented maps use the same labels and reset counts as the archive format."""
from test_pole_score import pair
from pole_score import evaluate
from pole_table import parse,table
from pole_verify import verify
from math import sin, cos
if not __debug__:
    raise RuntimeError('Enable assertions')
# Keep a third border coordinate nonvertical to exercise the Clear byte budget.
lines=[]
for j,m in enumerate(('analytic','table','neural')):
    a=pair((j+1)*3/512, j==2)
    a[8][:,210,:]=[-sin(.01),0,cos(.01)]
    result=list(evaluate(m,a))
    verify(m,a,iter(result))
    lines.extend(result)
data,parts=parse(lines)
rows=list(table(data))
assert len(rows)==14 and len(set(rows))==14
assert data['analytic','Commit','Early',8][-3:]==(1,1,209)
for tag in ('bytes','cell','part','primary'):
    i=next(i for i,x in enumerate(lines) if x.startswith(tag))
    for sub in ([],[lines[i]]*2):
        try: parse(lines[:i]+sub+lines[i+1:])
        except AssertionError: continue
        raise AssertionError(tag)
print('PASS three invented histories and eight mutations')
