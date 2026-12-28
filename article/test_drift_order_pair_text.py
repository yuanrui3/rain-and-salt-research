from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parent
def read(name):
    return (root / name).read_text()

pairs = read('DriftOrderPairs.md')
keys = read('DriftOrderKeys.md')
form = read('DriftOrderForm.md')
rows = read('drift-order-pairs.txt').splitlines()[2:]
assert len(rows) == 8
for row in rows:
    bits, output, n, main, both, gap, changed, safe, *labels = row.split()
    assert int(n) == 164 and int(changed) == 0 and float(gap) > 1e-9
    assert f'{float(gap):.10f}' in pairs or bits == '32'
    lo, hi = (10, 18) if output == 'rough' else (8, 20)
    assert list(map(int, labels)) == [lo,0,0,0,136,0,0,0,hi]
    assert f'{lo} lower, 136 tied and {hi} higher' in pairs
for line in read('drift-order-keys.txt').splitlines()[1:]:
    bits, output, n, *counts = line.split()
    assert counts[:5] == ['112','24','0','28','0']
    if bits == '16':
        assert ' to '.join(x.split('/')[0] for x in counts[5:]) in keys
assert '112 cancel' in keys and '24 have identical' in keys
totals = Counter()
for line in read('drift-order-form.txt').splitlines():
    if line.startswith('class '):
        p, m, z, count = map(int, line.split()[1:])
        totals[p,m] += count
    if line.startswith('pool '):
        p, m, z, _, n = line.split()[1:6]
        assert f'{p} positive, {m} negative and {z} zero directions on {n}' in form
assert [totals[k] for k in [(0,0),(1,0),(0,1),(1,1)]] == [136,14,4,10]
for text in ['136 force equality','14 permit only higher','4 permit only lower',
             '10 allow both strict signs','−1/656 and +1/656']:
    assert text in form
