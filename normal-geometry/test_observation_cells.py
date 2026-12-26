from fractions import Fraction as Q
from observation_cells import lengths

assert lengths(0,1,0,1)==(0,0,1)
assert lengths(0,1,1,2)==(0,1,0)
assert lengths(1,2,0,1)==(1,0,0)
assert lengths(0,5,1,3)==(2,1,2)
assert lengths(0,1,Q(1,5),Q(2,3))==(Q(1,3),Q(1,5),Q(7,15))
for args in ((1,1,0,1),(1,0,0,1),(0,1,1,0)):
    try:
        lengths(*args)
    except ValueError:
        continue
    raise AssertionError(args)
print('Interval directions, exact boundaries and rational partitions passed')
