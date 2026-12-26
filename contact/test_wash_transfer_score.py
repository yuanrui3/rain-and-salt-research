"""Invented locations and histories, without reading the reference replay."""
from contextlib import redirect_stdout
from io import StringIO
from wash_transfer_score import archive, balanced, discrete, scalar, report
from wash_transfer import add, halve

steps = [add(255,9),halve(255),add(255,-2),halve(255),add(255,7)]
f = balanced(steps)
for v in range(256):
    assert f(v)==max(0,min(255,v+9)//2-2)//2+7
for x,y in ((-12,15),(11,-11)):
    for first in (False,True):
        for end in (1,4,6,9,11,15,17):
            a,b,flag = archive(x,y,first,True,end)
            assert a==b and flag==((7 if first else 3)<=end<16)
            assert a(4 if y>=0 else 0)/16==scalar(x,y,first,True,end)
            for v in (5,11,233):
                assert a(v)==discrete(x,y,first,True,end,v)
for verdict,n in [('met',0),('missed',1)]:
    out = StringIO()
    with redirect_stdout(out):
        report({'Original scalar helper (mm)':(3,0,0,None),'Scalar depths (mm)':(3,0,0,None),'Vector depths (mm)':(3,n,n,None)})
    assert f'archive {verdict} the prescribed' in out.getvalue()
print('Invented histories, delayed stamp flags and mock outcomes passed.')

from wash_transfer_audit import verify
mock = {key:(value,0,0,None) for key,value in [
    ('Composition records',7956),('Discrete depths (units)',2036736),
    ('Scalar depths (mm)',7956),('Vector depths (mm)',31824),
    ('Original scalar helper (mm)',6188),('Record flags',144),
    ('Scalar contrasts (mm)',3978),('Vector contrasts (mm)',15912)]}
mock['Original scalar helper (mm)'] = (6188,884,.0625,(False,7,False,-8,-6))
mock['Single wash control (mm)'] = (256,128,.03125,(1,))
out = StringIO()
with redirect_stdout(out):
    report(mock)
text = out.getvalue()
verify(text)
for before,after in [('2036736','2036735'),('0.031250','0.000000'),('128','127'),('missed','met'),('884','0')]:
    assert before in text
    try:
        verify(text.replace(before,after,1))
    except AssertionError:
        continue
    raise AssertionError('Corrupted report passed')
print('Mock report counts verified and five alterations rejected.')
