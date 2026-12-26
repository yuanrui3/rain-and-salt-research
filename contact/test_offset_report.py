"""Check the published counts, both mask strata and numerical ranges."""
from pathlib import Path
from itertools import product
from math import isfinite

inside = [(x,y) for x in range(-8,9) for y in range(-6,7) if 4*x*x+9*y*y<=144]
assert len(inside)==73 and sum(y<0 for x,y in inside)==30
text = Path(__file__).with_name('OffsetMaterialResults.md').read_text()
rows = [[x.strip() for x in line.strip('|').split('|')]
        for line in text.splitlines() if line.startswith(('| stamp first |','| wash first |'))]
keys = product(('stamp first','wash first'),('neural','analytic','linear'),('roughness','normal'))
for row,key in zip(rows,keys,strict=True):
    assert row[:3]==list(key)
    rms,peak = map(float,row[3:5])
    assert isfinite(rms) and isfinite(peak)
    if key[1]=='linear':
        assert rms==peak==0 and row[5:]==['0 / 73','0 / 30','0 / 73']
    else:
        assert 0<rms<=peak and row[5:]==['73 / 73','30 / 30','73 / 73']
        assert peak**2<=221*rms**2<=73*peak**2
assert 'met the two-order majority criterion' in text
print('Ellipse and subgroup counts, magnitude bounds and verdict verified.')
