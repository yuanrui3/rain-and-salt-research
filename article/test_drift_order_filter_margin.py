"""Reconstruct the selected comparison in tie-band units."""
from decimal import Decimal as D
from pathlib import Path

root = Path(__file__).resolve().parent
doc = (root/'DriftOrderFilterMargin.md').read_text()
lines = (root/'drift-order-filter-margin.txt').read_text().splitlines()
assert len(lines)==34
rows = [[D(v)*10**9 for v in row.split()[1:]] for row in lines[1:]]
assert all(len(row)==6 and min(map(abs,row))>1 for row in rows)
assert min(min(map(abs,row)) for row in rows).quantize(D('.01'))==D('8.52')
for j,name in enumerate(lines[0].split()[1:]):
    v,k = min((abs(row[j]),i) for i,row in enumerate(rows))
    changes = [i for i,row in enumerate(rows) if row[0]*row[j]<0]
    group = ', '.join(map(str,changes)) or 'none'
    assert f'| {name} | {rows[0][j]:.2f} | {v:.2f} | {k} | {group} |' in doc
for k,row in enumerate(rows):
    if min(row)<0<max(row):
        cells = [f'{row[j]:.2f}'.replace('-','−') if j==0 or row[0]*row[j]<0 else '—'
                 for j in (0,1,3,4)]
        assert f'| {k} | '+' | '.join(cells)+' |' in doc
