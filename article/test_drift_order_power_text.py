"""Rebuild published tables from the two independently checked reports."""
from pathlib import Path

root = Path(__file__).resolve().parent
doc = (root/'DriftOrderPower.md').read_text()
other = (root/'DriftOrderRatio.md').read_text()
rows = [line.split() for line in (root/'drift-order-power.txt').read_text().splitlines()[1:]]
assert len(rows)==264
success = []
for j in range(8):
    original,*group = rows[j::8]
    b,grid = original[1:3]
    assert list(map(int,original[3:9]))==[0,0,2*int(j==0),0,2*int(j==1),0]
    columns = list(zip(*group))
    counts = [sum(map(int,c)) for c in columns[3:9]]
    maxima = [max(map(float,c)) for c in columns[9:]]
    if not any(counts[:4]) and grid=='power':
        success.append(int(b))
    fields = [b,grid,*map(str,counts),*(f'{v:.6e}' for v in maxima)]
    assert '| '+' | '.join(fields)+' |' in doc,fields
    if j%2==0:
        errors = [float(rows[i][k]) for k in (9,10) for i in (j,j+1)]
        line = '| '+b+' | '+''.join(f'{e:.6e} | ' for e in errors).rstrip()
        assert line in doc,line
assert success==[12,16] and 'At 12 bits per coordinate' in doc
assert '43 occurrences and lost four' in doc
gate = (root/'drift-order-gate.txt').read_text().splitlines()
failed = []
for line in (root/'drift-order-ratio.txt').read_text().splitlines()[1:]:
    i,p,n,b,r,e,f = line.split()
    g = gate[1+int(i)].split()
    count = int(n)*int(f)
    row = f'| {p} | {g[5]} → {g[7]} | {n} | {b} | {float(r):.6f} | {float(e):.6f} | {count} |'
    assert row in other,row
    if count:
        failed.append((p,b,count))
assert failed==[('5','12',11)] and 'All 11 failures' in other
assert 'more than doubled the magnitude in 11' in doc
