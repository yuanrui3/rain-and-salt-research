"""Reconstruct the manuscript example from archived distances and support counts."""
from fractions import Fraction as F
from itertools import combinations,product
from math import isclose
from pathlib import Path

root = Path(__file__).resolve().parents[1]
contact = root/'contact'
paper = (root/'article/ShortPaper.md').read_text()
note = (contact/'ActionRisk.md').read_text()
rows = [line.split() for line in (contact/'action-risk.txt').read_text().splitlines()]
factors = {tuple(row[1:4]):tuple(map(F,row[4:])) for row in rows if row[0]=='factor'}
losses = {tuple(row[1:6]):tuple(map(float,row[6:])) for row in rows if row[0]=='loss'}
assert len(factors)==12 and len(losses)==144
names = ['neural251','reference142','reference251']
actions = ['add','half','dry','clear']
channels = ['level','roughness','normal']
distances = {}
for row in (contact/'anchor-action-v2.txt').read_text().splitlines():
    parts = row.split()
    if parts[0]=='case':
        name = parts[1]+parts[2]
    if parts[0]=='effect':
        for ch,v in zip(channels,parts[2:5],strict=True):
            distances[name,actions[int(parts[1])],ch] = abs(float(v))
for (r,d,name,a,c),pair in losses.items():
    for score,weight in zip(pair,factors[r,d,name],strict=True):
        low = max(0,distances[name,a,c]-5.1e-13)
        high = distances[name,a,c]+5.1e-13
        assert float(weight)*low**2*(1-1e-12)<=score<=float(weight)*high**2*(1+1e-12)
for name,n in zip(names,[432,288,768],strict=True):
    assert factors['1/2','2',name]==(F(n,2*3**18),F(n,4*3**18))
assert F(432,768)==F(9,16) and '9/16' in paper and '9/16' in note
for name in names[::2]:
    v = losses['1/2','2',name,'add','roughness'][1]
    assert f'{v*1e11:.3f} × 10⁻¹¹' in note
    assert f"{distances[name,'add','roughness']:.5f}" in note
for ch,title in zip(channels,['Level','Roughness','Normal change'],strict=True):
    rev = ties = same = 0
    for r,d,a,(x,y) in product(['1/2','1/3'],['1','2'],actions,combinations(names,2)):
        p,q = [factors[r,d,z][0] for z in (x,y)]
        u,v = [losses[r,d,z,a,ch][1] for z in (x,y)]
        assert p!=q
        if isclose(u,v,rel_tol=1e-12,abs_tol=1e-24):
            ties += 1
        elif (p<q)==(u<v):
            same += 1
        else:
            rev += 1
    assert f'| {title} | {rev} | {ties} | {same} |' in note
    if ch=='roughness':
        assert f'{rev} of {rev+ties+same}' in paper
assert '../contact/ActionRisk.md' in paper and 'different sites' in paper
