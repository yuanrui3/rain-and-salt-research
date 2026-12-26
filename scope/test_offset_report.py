"""Rebuild every reported row by sampling quarter-code offsets on a common grid."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from material_bound import decode


def width(table,i,j,s):
    # Multiply all byte coordinates by four. Every transition is on the grid.
    diffs = []
    for k in range(-4,5):
        u = (4*i+k+2)//4
        v = (4*j+k+s+2)//4
        diffs.append(table[u]-table[v])
    return max(diffs)-min(diffs)


def check(row,mode,label,values):
    ratios = sorted(values)
    n = len(values)
    assert n in (16,96)
    middle = (ratios[n//2-1]+ratios[n//2])/2
    passed = sum(r <= F(1,2) for r in ratios)
    assert row == [mode,label,'0',str(n),*(format(float(x),'.6f') for x in
                   (ratios[0],middle,ratios[-1])),str(passed)]
    return passed


root = Path(__file__).resolve().parent
report = (root/'OffsetResults.md').read_text()
rows = [[v.strip() for v in line.strip('|').split('|')]
        for line in report.splitlines() if line.startswith('| ')][1:]
assert len(rows) == 21
for mode,total in [('neural',87),('analytic',86),('base',96)]:
    tables = [list(map(lambda v: F(float(v)),row)) for row in decode(mode)]
    pooled = []
    for i,j in combinations([38,115,179,242],2):
        ratios = []
        for t in tables:
            left,aligned,right = (width(t,i,j,s) for s in (-1,0,1))
            assert left+right > 0
            ratios.append(2*aligned/(left+right))
        check(rows.pop(0),mode,f'{i}, {j}',ratios)
        pooled.extend(ratios)
    assert check(rows.pop(0),mode,'All',pooled) == total
assert 'met the strict majority criterion (87 of 96)' in report
print('Quarter-code grid verified 21 rows, including all pooled medians and totals.')
paper = (root.parent/'PAPER.md').read_text()
assert paper.count('[87 of 96 neural cases](scope/OffsetResults.md), 86 of 96 analytic cases and all 96 base cases.') == 1
assert 'These constructed offsets do not measure the prevalence of shared errors under weather changes.' in paper
