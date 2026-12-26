"""Check the report with decimal rounding and a positional integer for each block."""
from decimal import Decimal, localcontext, ROUND_HALF_UP
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'scope'))
from material_bound import decode


def recount(row,bits):
    near = 0
    table = []
    scale = (1<<bits)-1
    with localcontext() as ctx:
        ctx.prec = 1200
        for v in row:
            x = Decimal.from_float(float(v))*scale
            near += abs(x-int(x)-Decimal('0.5')) <= Decimal('1e-12')*scale
            table.append(int(x.to_integral_value(rounding=ROUND_HALF_UP)))
    # Each nonzero-ended block begins with a positive digit. The base
    # exceeds every digit, so different lengths cannot collide.
    seen = set()
    labels = 1
    for a in range(255):
        if table[a] == table[a+1]:
            continue
        key = 0
        for b in range(a+1,256):
            change = table[b]-table[b-1]
            key = key*(2*scale+2) + change+scale+1
            if change and key not in seen:
                seen.add(key)
                labels += 256-(b-a)
    return labels,near


report = (root/'ShadedResults.md').read_text()
rows = [[v.strip() for v in line.strip('|').split('|')]
        for line in report.splitlines() if line.startswith('| ')][1:]
assert len(rows)==6
for mode in ('neural','analytic','base'):
    tables = decode(mode)
    for bits in (8,12):
        values = [recount(table,bits) for table in tables]
        counts = sorted(n for n,_ in values)
        hist = []
        for b in range(1,24):
            amount = sum(2**(b-1)<n<=2**b for n in counts)
            if amount:
                hist.append(f'{b} bits × {amount}')
        assert rows.pop(0)==[mode,str(bits),str(counts[0]),str((counts[7]+counts[8])/2),
                            str(counts[-1]),', '.join(hist),'16','0']
        assert len(counts)==16 and min(counts)>32768
        assert sum(n for _,n in values)==0
assert 'met the strict majority criterion (16 of 16 sites)' in report
print('All six summaries and boundary checks verified with decimal rounding and integer blocks.')
paper = (root.parent/'PAPER.md').read_text()
assert '18 bits × 1, 19 bits × 1, 20 bits × 8, 21 bits × 6' in report
assert '18 bits × 16' in report
assert '[18 to 21 bits](contact/ShadedResults.md) across the 16 neural tables' in paper
assert 'rounded linear base alone required 18 bits' in paper
assert 'give no estimate of visible error or game file size' in paper
