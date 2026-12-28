"""Compare uniform expectations to saved single sweeps, verify direction and table."""
from pathlib import Path
from itertools import product
from math import fsum
from sweep_geometry import audit

root = Path(__file__).resolve().parent
scores = audit((root/'cross-clock.txt').read_text().splitlines())
rows = (root/'balanced-sweep.txt').read_text().splitlines()
article = (root/'BalancedSweep.md').read_text()
seen = set()
for row in rows[1:]:
    p,a,metric,lo,mean,hi,label = row.split()
    key = p,a,metric
    assert key not in seen
    seen.add(key)
    l,m,h = map(float,(lo,mean,hi))
    assert l<m<h
    def uniform(arm):
        v = [scores[p,arm,k] for k in ('FF','FR','RF','RR')]
        return fsum(error if metric=='error' else drift**2 for drift,error,_ in v)/4
    expected = uniform('both')-uniform(a)
    assert abs(m-expected)<(1e-16 if metric=='error' else 1e-19)
    if p=='byte' and metric=='squared_drift':
        assert l< -1e-18<m and label=='yes'
        assert article.count(f'| {a} | {l*1e9:.3f} | {m*1e9:.3f} | {h*1e9:.3f} |')==1
    else:
        assert l>1e-12 and label=='no'
        if p=='byte':
            assert f'{l*1e6:.3f}' in article
assert seen==set(product(('byte','raw'),('main','scaled','coarse'),('error','squared_drift')))
