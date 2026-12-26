"""Independent rational verification of the interval-projection inequality."""
from fractions import Fraction as Q
from itertools import product
from cap_mean import scalar


def risk(a,b,p,x):
    return p*(a-x)**2+(1-p)*(b-x)**2


a,b,r = Q(1,5),Q(3,5),Q(3,10)
half = Q(1,2)
assert risk(a,b,half,scalar(a,b,half,r))==Q(4,100)
assert risk(a,b,half,scalar(a,b,1,r))==Q(5,100)
assert risk(a,b,Q(99,100),scalar(a,b,1,r))==Q(108,10000)
grid = [Q(i,5) for i in range(6)]
probabilities = [Q(i,8) for i in range(9)]
cases = tight = 0
for a,b,r in product(grid,repeat=3):
    if abs(a-b)>2*r:
        continue
    for p,q in product(probabilities,repeat=2):
        oracle = scalar(a,b,p,r)
        rounded = scalar(a,b,q,r)
        delta = risk(a,b,p,rounded)-risk(a,b,p,oracle)
        bound = (p-q)**2*(a-b)**2
        assert 0<=delta<=min(bound,2*abs(p-q)*r*r)
        tight += int(bound>0 and delta==bound)
        cases += 1
assert 0<tight<cases
print('PASS',cases,'exact scalar regret checks including',tight,'positive equalities')
