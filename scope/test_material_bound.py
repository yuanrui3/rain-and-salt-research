"""Check the reported decision, denominator and an ideal affine control."""
from fractions import Fraction as F
from math import inf
from pathlib import Path
from material_bound import PAIRS, stats
from integer_bound import bounds

assert stats([(0,0),(inf,inf),(F(16),F(25)),(F(1),F(1))]) == (
    '1 | 1 | 2 | 1.000000 | 1.125000 | 1.250000 | 1',1,2)
assert stats([(F(16),F(25)-F(1,10**12))])[1] == 0
assert stats([(0,0),(inf,inf)])[1:] == (0,0)
ramp = [F(k,255) for k in range(256)]
for pair in PAIRS:
    assert bounds(pair,ramp) == ((inf,inf) if F(7,10) in pair else (128,256))

report = Path(__file__).with_name('MaterialBoundResults.md').read_text()
rows = [[v.strip() for v in line.strip('|').split('|')]
        for line in report.splitlines() if line.startswith('| ')][1:]
assert len(rows) == 21
for i,mode in enumerate(('neural','analytic','base')):
    part = rows[7*i:7*i+7]
    assert all(row[0] == mode and len(row) == 9 for row in part)
    assert [row[1] for row in part] == [
        '0.15, 0.45','0.15, 0.70','0.15, 0.95','0.45, 0.70',
        '0.45, 0.95','0.70, 0.95','All']
    for row in part[:-1]:
        if '0.70' in row[1]:
            assert row[2:] == ['16','0','0','—','—','—','0']
        else:
            assert row[2:5] == ['0','0','16'] and row[8] == '16'
            lo,mid,hi = map(float,row[5:8])
            assert 1.25 < lo <= mid <= hi
    for k in (2,3,4,8):
        assert sum(int(row[k]) for row in part[:-1]) == int(part[-1][k])
    finite = [row for row in part[:-1] if row[4] == '16']
    assert part[-1][5] == min(row[5] for row in finite)
    assert part[-1][7] == max(row[7] for row in finite)
    assert min(row[6] for row in finite) <= part[-1][6] <= max(row[6] for row in finite)
assert 'met the strict majority criterion (48 of 48 finite positive cases)' in report
print('Checked affine factors, thresholds, counts and decision.')
