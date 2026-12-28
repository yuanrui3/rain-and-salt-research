"""Verify units, signs, and the distinction between full and partial refinement."""
from decimal import Decimal as D
from pathlib import Path
HERE=Path(__file__).resolve().parent
assert __debug__
text=(HERE/'ReferenceCross.md').read_text()
lines=[v.split() for v in (HERE/'reader-reference-cross.txt').read_text().splitlines()]
def cell(x,m,n):
    return format(D(x)*m,f'+.{n}f').replace('-','−')
for i,(a,b) in enumerate([(10,10),(10,2),(2,10),(2,2)]):
    p=lines[1+6*i:7+6*i]
    assert all(r[:2]==[str(a),str(b)] for r in p)
    assert [r[2] for r in p]==['changed_cover_gate_frost','coarse','main','both','higher_minus_lower','direction_changes']
    assert list(map(int,p[0][3:]))==[[0,0,0],[0,0,1],[1,1,0],[1,1,0]][i]
    assert list(map(int,p[5][3:]))==[[0,0,0],[0,1,1],[1,0,0],[1,0,0]][i]
    assert D(p[1][3])<min(D(p[2][3]),D(p[3][3]))
    for j in range(3,6):
        assert abs(D(p[3][j])-D(p[2][j])-D(p[4][j]))<D('2e-15')
    x,y,z=p[4][3:]
    assert f'| {a} | {b} | {cell(x,1000,6)} | {cell(y,10**6,3)} | {cell(z,10**6,3)} |' in text
for name in ['ShortPaper.md','../PAPER.md']:
    paper=(HERE/name).read_text()
    assert 'only the common interval' in paper and '0.000649 µm' in paper and 'ReferenceCross.md)' in paper
