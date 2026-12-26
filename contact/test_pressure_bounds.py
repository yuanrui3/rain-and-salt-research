"""Compare exact extrema against direct enumeration of unordered fixtures."""
from itertools import combinations_with_replacement
from pressure_bounds import bounds


def excess(row,t):
    return sum(q-t for q in row if q>t)


cases = {}
for n in range(1,8):
    for row in combinations_with_replacement(range(1,10),n):
        for threshold in range(11):
            key = n,sum(row),max(row),threshold
            cases.setdefault(key,set()).add(excess(row,threshold))
for key,totals in cases.items():
    assert bounds(*key) == (min(totals),max(totals))
assert bounds(0,0,0,4) == (0,0)
for bad in [(0,1,0,4),(2,5,5,4),(3,16,5,4),(1,0,0,4),(2,3,2,False)]:
    try:
        bounds(*bad)
    except ValueError:
        continue
    raise AssertionError(bad)
a,b = (8,4,4,4),(8,8,3,1)
assert sum(a)==sum(b)==20 and max(a)==max(b)==8
assert (excess(a,4),excess(b,4)) == bounds(4,20,8,4) == (4,8)
print(len(cases),'summary tuples matched exhaustive extrema')

from fractions import Fraction as F
from window_summary import pack

factor = F(1,1000)*F(1,10**7)*250*10**6
assert factor == F(1,40)
def observe(values):
    area = F(16,10000)
    impulse = sum(values)*250*area/1000
    events = pack(0,'L'*len(values)+'CCC').events(0)
    return impulse,max(values),events
assert observe(a*6) == observe(b*6)
assert factor*excess(a*6,4) == F(3,5) < 1 < factor*excess(b*6,4) == F(6,5)
