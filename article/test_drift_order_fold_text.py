from pathlib import Path

here = Path(__file__).resolve().parent
def read(name):
    return (here/name).read_text()

fold = read('DriftOrderFolds.md')
proj = read('DriftOrderProjection.md')
xy = read('DriftOrderXY.md')
paper = read('ShortPaper.md')
table = read('drift-order-folds.txt').splitlines()
for line,title in zip(table[-4:],['Normalize in binary32','Normalize in binary32 and repack',
                                   'Normalize in half','Keep raw half'],strict=True):
    *values,joint = map(int,line.split()[1:11])
    counts = [sum(values[j::3]) for j in range(3)]
    changes = 32-sum(values[::4])
    assert '| '+' | '.join([title,*map(str,counts),str(changes),str(joint)])+' |' in fold
def sci(x):
    return f'{abs(float(x)):.3e}'
rows = [line.split() for line in table[146:151]]
assert all(r[0]=='29' for r in rows)
assert sci(rows[0][4])=='8.317e-07' and '−8.317 × 10⁻⁷' in fold
assert sci(rows[-1][4])=='1.030e-06' and '+1.030 × 10⁻⁶' in fold
assert all(r[-1]=='0' for r in rows)
def signed(x):
    return f'{float(x)*1e10:+.3f}'.replace('-','−')
data = read('drift-order-projection.txt').splitlines()[30].split()
assert data[0]=='29'
for k in range(3):
    assert '| '+' | '.join(map(signed,data[21+3*k:24+3*k]))+' |' in proj
assert all(signed(x) in proj for x in data[-3:])
out = read('drift-order-xy.txt').splitlines()
for mode,title in [('xy','Keep binary32'),('xy_half','Round back to half')]:
    cases = [line.split() for line in out[1:67] if line.split()[1]==mode]
    assert len(cases)==33 and min(float(r[8]) for r in cases)>0.9937
    errors = [f'{max(float(r[j]) for r in cases):.6e}' for j in [9,10]]
    assert f'| {title} | {errors[0]} | {errors[1]} | {int(mode=="xy_half")} |' in xy
    if mode=='xy_half':
        assert all(int(r[7])==0 for r in cases)
    else:
        assert sci(cases[29][4])=='6.987e-07' and '−6.987 × 10⁻⁷' in xy
assert 'assignment 29' in paper and 'DriftOrderXY.md' in paper
