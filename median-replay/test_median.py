"""Independent exhaustive check with atoms, ties, unequal costs and common actions."""
from fractions import Fraction as Q
from itertools import product

n = 5
# Every pair of switch locations, including coincident changes.
tested = 0
for mass in product(range(3),repeat=n):
    total = sum(mass)
    if not total:
        continue
    medians = [i for i in range(n) if 2*sum(mass[:i+1])>=total and 2*sum(mass[i:])>=total]
    for a,b in product(range(n+1),repeat=2):
        traces = [(i<a,i>=b) for i in range(n)]
        losses = [sum(m*((x!=u)+7*(y!=v)) for m,(u,v) in zip(mass,traces,strict=True))
                  for x,y in traces]
        left,right = sum(mass[:a]),sum(mass[:b])
        exact = min(left,total-left)+7*min(right,total-right)
        assert medians and min(losses)==exact==max(losses[i] for i in medians)
        free = left*(total-left)+7*right*(total-right)
        assert free<=exact*total<=2*free
        tested += 1

heats = [Q(2*i+1,200) for i in range(100)]
half = Q(1,2)
window = lambda x: Q(49,100)<x<Q(51,100)
trajectory = lambda x: (x<Q(49,100),x<Q(51,100))
assert sum(trajectory(x)==trajectory(half) for x in heats)==2
assert sum(trajectory(x)==trajectory(0) for x in heats)==49
assert sum(window(x)!=window(half) for x in heats)==98
assert sum(window(x)!=window(0) for x in heats)==2
def cost(x):
    return sum((x<c)!=(y<c) for y in heats for c in (Q(2,5),Q(3,5)))
assert cost(half)==80 and cost(0)==cost(1)==100
print('PASS',tested,'weighted median comparisons and three limits')
