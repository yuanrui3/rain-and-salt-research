from fractions import Fraction as Q
from grid_report import certified_spacing,report


def exact(v):
    return v,v


assert certified_spacing([])==(Q(1),2)
assert certified_spacing([exact(Q(1,7))])==(Q(1,7),4)
assert certified_spacing([(Q(1,6),Q(2,3)),exact(Q(3,4))])==(Q(1,12),4)
try:
    certified_spacing([(Q(1,6),Q(2,3)),exact(Q(1,2))])
except ArithmeticError:
    pass
else:
    raise AssertionError('Overlap accepted')
samples = {2:{8:(3,0,1,None,(1,0,5,4,1,0,5)),16:(3,0,0,3,None)}}
s = report(samples,Q(1,6),3,{2:2},3)
assert '10 bytes at 16 bits' in s and 'Impossible cell' in s
assert '| 2 | 8 | 1 | 0 | 5 | 4 | 1 | 0 | 5 |' in s
assert '| 2 | 2 | 3 | 1 |' in s
s = report(samples,Q(1,6),3,{2:2},2)
assert 'none of the tested grids fit' in s and 'Over budget' in s
print('PASS spacing equality, endpoint widths, first blocked cell and cost verdicts')
