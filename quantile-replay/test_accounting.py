"""Audit hypothetical cost ratios from the verified report without executing a model."""
from fractions import Fraction as Q
from pathlib import Path
from hashlib import sha256

p = Path(__file__).with_name('Results.md')
assert sha256(p.read_bytes()).hexdigest()=='81508c8fa17347c5702c9039a3f8c8491974b400c16f92a1dd39474736d0e157'
data = {}
for line in p.read_text().splitlines():
    if not line.startswith('| '):
        continue
    row = [x.strip().replace(',','') for x in line.split('|')[1:-1]]
    if len(row)!=9 or row[1] not in ('-2','-3','-4'):
        continue
    b,m,changes,ends,individual,shared,full,peak = map(int,row[:8])
    assert (b,m) not in data
    assert ends==4436 and full==2218*(2**b-1) and individual==changes*b
    data[b,m] = (changes,ends,individual,shared,full)
assert len(data)==9
note = p.with_name('Accounting.md').read_text()
table = [row for row in note.splitlines() if row.startswith(('| 1 |','| 4 |','| 8 |'))]
assert len(table)==3
for idx,b in enumerate((1,4,8)):
    changes,ends,individual,shared,full = map(sum,zip(*(data[b,t] for t in (-2,-3,-4))))
    assert changes==243031
    e1,e2 = ends+shared,ends+full
    s1,s2 = 721*ends+individual,721*ends+changes*(2**b-1)
    heat_gain = 1-Q(e1,e2)
    symbol_gain = 1-Q(s1,s2)
    assert heat_gain<=symbol_gain
    for cost in (0,1,10,100,1000,10**7):
        gain = 1-Q(cost*e1+s1,cost*e2+s2)
        assert gain==(cost*e2*heat_gain+s2*symbol_gain)/(cost*e2+s2)
        assert heat_gain<=gain<=symbol_gain
    expected = (f'| {b} | {e1:,} | {e2:,} | {s1:,} | {s2:,} | '
                f'{float(100*heat_gain):.4f}% | {float(100*symbol_gain):.4f}% |')
    assert table[idx]==expected
    assert f'{ends:,} endpoint starts and {ends*721:,} endpoint symbols' in note
    assert f'{changes:,} changed coordinates' in note
    peak = max(int(line.split('|')[-3].strip()) for line in p.read_text().splitlines()
               if line.startswith(f'| {b} | -'))
    if b==4:
        assert peak==15 and 'all 15 interior positions' in note
    if b==8:
        assert f'{peak} out of {2**b-1}' in note
print('PASS 18 exact cost mixtures, three accounting rows and peak counts')
