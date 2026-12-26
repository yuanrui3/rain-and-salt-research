"""Test the common-quantile condition with atoms and both tie conventions."""
from fractions import Fraction as Q
from itertools import product

n = 0
for counts in product(range(3),repeat=4):
    total = sum(counts)
    if total==0:
        continue
    for a,b in product(range(1,5),repeat=2):
        tau = Q(b,a+b)
        quantiles = [j for j in range(4) if sum(counts[:j])<=tau*total<=sum(counts[:j+1])]
        assert quantiles
        for k in range(5):
            risks = [sum(m*(b if j<k else a) for i,m in enumerate(counts) if (i<k)!=(j<k))
                     for j in range(4)]
            assert all(risks[j]==min(risks) for j in quantiles)
            n += 1

# Ten equally likely bins give exact masses for both thresholds.
risks = [[sum((b if j<k else a) for i in range(10) if (i<k)!=(j<k))
          for j in range(10)] for k,a,b in ((4,3,1),(6,1,3))]
assert sum(map(min,risks))==12
joint = list(map(sum,zip(*risks)))
assert min(joint)==18 and joint[4]==joint[5]==24
print('PASS',n,'asymmetric decisions and incompatible optima')
