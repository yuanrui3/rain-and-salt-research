from pathlib import Path

here = Path(__file__).resolve().parent

def read(name):
    return (here/name).read_text()

steps = read('DriftOrderSteps.md')
for row,word in zip([r for r in read('drift-order-steps.txt').splitlines() if r.startswith('sign ')],
                    ('Lower','Equal','Higher'),strict=True):
    _,s,_,n,_,t = row.split()
    assert f'| {word} | {n} | {t} |' in steps
slope = read('DriftOrderSlope.md')
ramp,ratios,grid = read('drift-order-slope.txt').splitlines()
assert ramp.split()[1].replace('e-05',' × 10⁻⁵') in slope
assert all(value in slope for value in ratios.split()[1::2])
assert 'independent check reconstructs every entry' in slope
for k in grid.split()[3::2]:
    assert f'{int(k)/100:.2f}%' in slope
box = read('DriftOrderBox.md')
paper = read('ShortPaper.md')
rows = read('drift-order-box.txt').splitlines()
_,a,_,b = rows[0].split()
assert f'Only {a} of 255' in box and f'other {b}' in box
_,lo,_,hi,_,u = rows[-1].split()
assert int(lo)+1==int(hi) and u=='0'
for k,kind,phrase in [(lo,'positive','proof visited'),(hi,'negative','witness appeared within')]:
    record, = [line for line in rows if line.startswith(f'radius {k} {kind} ')]
    assert f'{phrase} {record.split()[4]} nodes' in box
    for doc in (box,paper):
        assert f'{int(k)/100:.2f}%' in doc
assert 'This does not imply a reversal for the trained material.' in paper
assert 'increasing response' in paper and 'relative to a linear ramp' in paper
