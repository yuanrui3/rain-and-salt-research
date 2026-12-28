from fractions import Fraction
from itertools import permutations
from random import Random
from sweep_assignment import certify, minimize, interval, crossing


def reject(*args):
    try:
        certify(*args)
    except AssertionError:
        return
    raise AssertionError('bad witness')


rng = Random(571)
for size in (4,8):
    choices = set(permutations(list(range(4))*(size//4)))
    for width in (0,1,20,10**24):
        for _ in range(4):
            cost = [[rng.randint(-width,width) for _ in range(4)] for i in range(size)]
            brute = [sum(r[j] for r,j in zip(cost,c,strict=True)) for c in choices]
            a,p,v = minimize(cost)
            assert v==min(brute)
            assert -minimize([[-k for k in row] for row in cost])[2]==max(brute)
            reject(cost,[0]*size,p,v)
            reject(cost,a,p,v+1)
            reject(cost,a,[10**30,0,0,0],v)
            reject(cost,a[:-1],p,v)

assert interval([[.125,.375,.625,.875]]*4,4)==(Fraction(1,2),)*2
t = Fraction(1,100)
assert crossing(-t,t,1000,t)=='uncertain'
assert crossing(-2*t,2*t,1000,t)=='yes'
assert crossing(0,0,1000,t)=='no'
