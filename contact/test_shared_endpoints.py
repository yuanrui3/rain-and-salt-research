"""Post hoc witness for the one missing eight-bit neural class."""
from itertools import combinations
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scope'))
from material_bound import decode


def rounded(x):
    a,b = float(x).as_integer_ratio()
    return (510*a+b)//(2*b)


tables = [list(map(rounded,row)) for row in decode('neural')]
assert len(tables)==16 and all(len(row)==256 for row in tables)
def action(s):
    return tuple(r[min(255,s+1)]-r[s] for r in tables)


# Every constant history gives zero contrast without the final action.
labels = [action(i) for i in range(256)]
assert [(a,b) for a,b in combinations(range(256),2) if labels[a]==labels[b]]==[(0,255)]
assert labels[0]==labels[255]==(0,)*16
assert labels[1]==(1,)*16
assert len({(labels[s],labels[min(255,s+1)]) for s in range(256)})==256
report = Path(__file__).with_name('SharedArchiveResults.md').read_text().splitlines()
for h,expected in [(0,5559935),(1,5559936)]:
    rows = [line for line in report if line.startswith(f'| neural | 8 | {h} |')]
    assert len(rows)==1 and int(rows[0].split('|')[5])==expected
print('Only zero and cap coincide. One positive step distinguishes them at every site.')
