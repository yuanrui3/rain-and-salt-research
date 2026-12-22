"""Recompute printed intervals and check the selection breakdown."""
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
from pathlib import Path

root = Path(__file__).resolve().parent
paper = (root/'OrderResults.md').read_text()
rows = (root/'order.txt').read_text().splitlines()[1:]
assert len(rows)==2
for step,line in zip(('2','10'),rows):
    fields = line.split()
    assert fields[0]==step and fields[-1]=='worse'
    u,o,l,h,x,y,a,b = map(D,fields[1:9])
    assert h<o<u and y<x and b<a and x-y>u-o
    for s,t,v in ((u,x,a),(o,y,b)):
        assert abs((121*s+391*t)/512-v)<=D('1e-9')
    lo = l.quantize(D('.000001'),rounding=ROUND_FLOOR)
    hi = h.quantize(D('.000001'),rounding=ROUND_CEILING)
    assert sum(map(int,fields[9:12]))==121
    counts = ' / '.join(fields[9:12])
    assert f'| {step} s | {u:.6f} | {o:.6f} | {lo}–{hi} | {counts} |' in paper
    assert f'| {step} s | {x:.6f} | {y:.6f} | {a:.6f} | {b:.6f} |' in paper
print('PASS order table, decisions and subgroup weights')
