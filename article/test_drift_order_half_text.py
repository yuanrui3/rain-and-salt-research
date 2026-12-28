from pathlib import Path
from fractions import Fraction as F
here = Path(__file__).resolve().parent

def read(name):
    return (here/name).read_text()

half = read('DriftOrderHalf.md')
tail = read('DriftOrderTail.md')
paper = read('ShortPaper.md')
rows = read('drift-order-half.txt').splitlines()
den = int(rows[0].split()[1])
for title,values in [('One threshold',rows[1].split()[2::2]),('One threshold per site',rows[3].split()[1:])]:
    assert '| '+title+' | '+' | '.join(f'{int(x)/den:.6e}' for x in values)+' |' in half
mean,sd,fraction,cantelli = map(float,rows[-1].split())
assert f'mean {mean:.6e} and standard deviation {sd:.6e}' in half
assert f'{fraction:.2%}' in half and cantelli<0.004265 and '0.004265' in half
assert '8954 common threshold intervals' in half and '8954 0 0' in rows[2]
bounds = read('drift-order-tail.txt').splitlines()
assert bounds[0]=='groups 288 constant 0' and '288 independent contributions' in tail
assert len(bounds)==17 and '15 bounds' in tail
assert F(bounds[-1].split()[2])<F('2.025e-45')
assert 'at most 2.025 × 10⁻⁴⁵' in tail and 'correlated rounding' in tail
assert 'half throughout' in paper and 'independent table draws' in paper
assert 'DriftOrderArithmetic.md' in paper and 'DriftOrderTail.md' in paper
