"""Check the complete control grid and primary summary."""
from pathlib import Path
from itertools import product
root = Path(__file__).resolve().parent
doc = (root/'ScheduleProxy.md').read_text()
rows = [r.split() for r in (root/'schedule-proxy.txt').read_text().splitlines()[1:]]
fits = 'endpoint history schedule both main scaled'.split()
assert len(rows)==48
assert {tuple(r[:3]) for r in rows}==set(product(fits,['early','late','smaller','larger'],['reference','predicted']))
for a,b,c,t,l,m,i,r,n,s,w in rows:
    assert s==w=='0'
    if b=='smaller':
        assert min(map(float,(i,r,n)))>1e-9 and int(t)>=255
        if c=='reference':
            assert f'| {a} | {t} | {l} | {m} | {float(r)*1e6:+.3f} | {float(n)*1e6:+.3f} |' in doc
assert 'None of the six corrections' in doc and 'at least 255 histories' in doc
