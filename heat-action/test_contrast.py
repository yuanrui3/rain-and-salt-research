"""Exact joint and marginal risks for constructed symbols on one record."""
from fractions import Fraction as Q
from itertools import product


def loss(states,weights,chosen):
    return sum(w*(u-chosen)**2 for u,w in zip(states,weights,strict=True))


def costs(a,b,weights,mid):
    return [loss(values,weights,values[mid]) for values in
            (a,b,[x-y for x,y in zip(b,a,strict=True)])]


w = [Q(9,20),Q(1,10),Q(9,20)]
a,b = (1,1,0),(1,0,0)
assert costs(a,b,w,1)==[Q(9,20),Q(9,20),Q(9,10)]
assert costs(a,b,w,0)==[Q(9,20),Q(11,20),Q(1,10)]
assert costs(a,b,w,2)==[Q(11,20),Q(9,20),Q(1,10)]
count = 0
for x,y,z,t in product(range(-2,3),repeat=4):
    for i in range(1,20):
        weights = [Q(i,20),1-Q(i,20)]
        left,right = [costs((x,y),(z,t),weights,j) for j in [0,1]]
        pred = left if i>=10 else right
        assert pred==list(map(min,left,right))
        count += 1
print('PASS',count,'joint single-switch contrasts and separate majority counterexample')
