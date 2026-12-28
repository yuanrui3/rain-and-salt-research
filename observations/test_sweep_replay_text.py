"""Check claims and units against both independent calculations."""
from fractions import Fraction as F
from pathlib import Path

root = Path(__file__).resolve().parent
doc = (root/'SweepReplay.md').read_text()
exact = (root/'SweepExact.md').read_text()
replay = (root/'sweep-replay.txt').read_text().splitlines()[1:]
sums = (root/'sweep-sum.txt').read_text().splitlines()[1:]
changes = (root/'sweep-rounding-check.txt').read_text().splitlines()[1:]
assert len(replay)==len(sums)==12 and len(changes)==24
assert '7,872' in doc and len(replay)*164*4==7872
for metric,number,text in [('error','3.69e-6','3.69 × 10⁻⁶'),('squared_drift','6.51e-9','6.51 × 10⁻⁹')]:
    margins = [F(int(r[-1]),10**24) for r in map(str.split,replay) if r[2]==metric]
    assert min(margins)>F(number) and text in doc
assert sum(int(r.split()[3]) for r in sums)==850 and '850 changed' in doc
assert all(r[3]=='0' for r in map(str.split,sums) if r[2]=='error')
assert max(F(r.split()[4]) for r in sums)<F('8.48e-22') and '8.48 × 10⁻²²' in doc
assert sums[1].split()[-4:]==['104','105','105','105']
assert '105 flat rows instead of 104' in doc and '104 rows were flat' in exact
row, = [r for r in map(str.split,changes) if r[6]!='0']
assert row[:7]==['raw','scaled','squared_drift','high','0','7','7']
assert row[7]==row[8] and f'{float(F(row[7]))*1e25:.3f} × 10⁻²⁵' in exact
assert 'seven of the 48' in exact and 'None attained it' in exact
