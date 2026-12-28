from pathlib import Path
from fractions import Fraction as F

root = Path(__file__).resolve().parent
data = (root/'drift-order-unit.txt').read_text().splitlines()
text = (root/'DriftOrderUnit.md').read_text()
paper = (root/'ShortPaper.md').read_text()
den,err,width = map(int,data[0].split()[1::2])
lo,hi,down,near,up = map(int,data[2].split())
n,a,b = map(int,data[4].split()[1:])
def display(x):
    s = f'{x/den:.6e}'
    assert abs(F(s)-F(x,den))+F(err,den)<F('4.59e-13')
    return s
assert f'| Arbitrary consistent table | {display(lo)} | {display(hi)} |' in text
assert f'| One shared threshold | {display(a)} | {display(b)} |' in text
assert f'nearest-even control gave {display(near)}' in text
assert f'All {n} threshold intervals stayed positive' in text
assert lo>err and width==3 and '4.59e-13' in text
assert 'all 16 sites keep a positive squared drift difference' in text
assert 'all 16 sites' in paper and 'DriftOrderUnit.md' in paper
assert 'raw normals' in paper and 'after exact normalization' in paper
