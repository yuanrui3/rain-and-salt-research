from fractions import Fraction as Q
from translated_cell import certify,interior_samples,cell

groups = [(Q(1),Q(2),[]),(Q(3),Q(3),[])]
assert list(interior_samples(groups,4))==[Q(1,2),Q(5,2),Q(7,2)]
try:
    list(interior_samples(groups[::-1],4))
except ArithmeticError:
    pass
else:
    raise AssertionError('Unordered ages accepted')

# A separate toy forcing, zero deposition, no material thresholds.
def forcing(t):
    return [0,.5,t,-1,1,0,0,0,0,0,0]


rates = Q(3043,8500),Q(41652,104650),Q(0)
samples = [(Q(0),Q(1), (1,0)),(Q(1),Q(2),(0,0))]
def codes(h,r):
    return int(h<0),0,int(r>0),0


assert certify(samples,forcing,rates,codes)==2

def broken(*args):
    x = cell.advance(*args)
    x[:,0] += .01
    return x


for f,rows in [(broken,samples),(cell.advance,[(Q(0),Q(1),(0,0))])]:
    try:
        certify(rows,forcing,rates,codes,f)
    except (AssertionError,ArithmeticError):
        continue
    raise AssertionError('Inconsistent state or observation accepted')
print('PASS independent translated cell, subdivision and wrong symbol controls')
