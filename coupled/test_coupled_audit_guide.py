"""Bind the synthesis to the original paired intervals and follow-up reports."""
from pathlib import Path
import re

assert __debug__
root=Path(__file__).resolve().parent
guide=(root/'CoupledAuditGuide.md').read_text()
def report(name):
    return (root/('coupled-audit-'+name+'.txt')).read_text().splitlines()

def row(name,prefix):
    match,=[s.split() for s in report(name) if s.startswith(prefix+' ')]
    return match

results=(root/'results.txt').read_text().splitlines()
actions=[results[i+4].split() for i,x in enumerate(results) if x.startswith('stream/neural minus coarse/neural')]
for split,label,action in zip(('test','longer'),('Ordinary','Longer'),actions,strict=True):
    assert action[:2]==['action','error']
    gap,lo,hi=[x.strip('[],') for x in action[2:]]
    assert float(lo)<0<float(hi)
    assert f'| {label} | {gap} | [{lo}, {hi}] |'.replace('-','−') in guide
    assert f"{float(row('clear',split+' neural original')[3]):+.7f}"==gap
clear=row('clear','longer neural clear')
assert f'{float(clear[3]):+.6f}' in guide
assert f'{clear[-1]} of the {row("clear","longer counts")[-1]} affected nights' in guide
assert row('quota','neural upper')[2]=='23' and row('quota','neural witness')[2]=='24'
assert row('joint','neural')[1]=='24' and '24 selected switches' in guide
assert row('uniform','10s counts')[2:6]==['32768','12','0','0']
assert 'None of 32,768 balanced shuffles' in guide
assert all(row('common',tag)[-1]=='1' for tag in ('reference','neural'))
assert row('free','decimal')[-1]=='1'
assert 'Both intervals include zero.' in guide and 'failed its joint criterion' in guide
assert (root/'README.md').read_text().count('](CoupledAuditGuide.md)')==1
for target in re.findall(r'\]\(([^)]+)\)',guide):
    assert (root/target).is_file()
