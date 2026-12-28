"""Verify the endpoint intervention table and affected-night counts."""
from pathlib import Path

HERE=Path(__file__).resolve().parent
assert __debug__
text=(HERE/'CoupledAuditClear.md').read_text()
lines=[r.split() for r in (HERE/'coupled-audit-clear.txt').read_text().splitlines()]
data={tuple(r[:3]):r[3:] for r in lines if r[1]!='counts'}
expected=[]
for split,title in [('test','Ordinary'),('longer','Longer')]:
    for key,name in [('scalar','Intensity'),('reference','Analytic roughness'),('neural','Neural roughness')]:
        assert data[split,key,'clear']==data[split,key,'both']
        values=[f'{float(data[split,key,tag][0]):+.6f}'.replace('-','−') for tag in ('original','large','clear')]
        expected.append('| '+' | '.join([title,name,*values])+' |')
assert expected==[r for r in text.splitlines() if r.startswith(('| Ordinary','| Longer'))]
assert data['longer','neural','clear'][1:]==['37','44','47']
assert data['longer','neural','large'][1:]==['3','123','2']
assert ['longer','counts','5','5','84','84'] in lines
assert all(s in text for s in ('47 of the 84','37 improvements','44 nights','improved three nights and worsened two'))
