"""Only invented arrays and summaries."""
from itertools import product
from math import nextafter, nan
from joint_score import quantize, summary, labels

assert quantize(0,True)==(128,True,True)
assert quantize(nextafter(0,-1),True)==(127,True,False)
assert quantize(.5,False)==(128,True,True)
assert quantize(-1,True)==(0,False,False)
assert quantize(1,True)==(255,False,False)
for x in (-2,2,nan):
    try:
        quantize(x,True)
    except ValueError:
        continue
    raise AssertionError('Invalid input accepted')
for a,b,c in product(range(2),repeat=3):
    assert labels([(0,0,0,0),(a,b,c,0)])==(1,1+bool(a or b or c),1+bool(a or b or c))
assert labels([(0,0,0,0)]*256)==(1,1,1)
for n in (8,9):
    assert summary([(2,2,3)]*n+[(2,2,2)]*(16-n))[1]==n
print('Synthetic signed normal ties, vector counts and width boundaries passed.')

from joint_score import tuple_count
from joint_observation import vector_count
for n in range(1,6):
    for t in product(tuple(product((0,1),repeat=2)),repeat=n):
        assert tuple_count(t)==vector_count(t,1)
print('All 1,364 invented vector tables matched the tuple calculation.')
