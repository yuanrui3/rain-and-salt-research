"""Check tangency and attainment exactly in the rational basis 1, sqrt(2)."""
from fractions import Fraction as F
from itertools import combinations_with_replacement
from math import sqrt
from pathlib import Path
import numpy as np
from drift_order_filter import lift,blocks,unit


def add(*terms):
    return tuple(map(sum,zip(*terms,strict=True)))


def times(x,y):
    a,b = x
    c,d = y
    return a*c+2*b*d,a*d+b*c


def scale(k,x):
    return tuple(k*t for t in x)


def line(c,t):
    return add(times(c,c),scale(2,times(c,t)))


one = (1,0)
a = (-1,1)
aa = times(a,a)
assert aa==(3,-2) and add(aa,scale(2,a))==one
weight = (2,-1)
assert add(weight,a)==one
assert add(weight,scale(-1,aa))==a
assert line(a,one)==one
assert line(a,scale(-1,a))==scale(-1,aa)
assert add(weight,scale(-1,times(a,aa)),scale(-1,aa))==scale(2,aa)
assert scale(F(1,8),scale(2,aa))==(F(3,4),F(-1,2))
assert f'{(3-2*sqrt(2))/4:.7f}'=='0.0428932'

# Check both slack factorizations and compare rational four-site gaps
# to the irrational bound by squaring a nonnegative quantity.
grid = [F(i,8) for i in range(-8,9)]
for t in grid:
    p = (t,0)
    for c in [a,(F(1,2),0),one]:
        slack = add(line(c,p),(-t*abs(t),0))
        if t<=0:
            v = add(p,c)
            assert slack==times(v,v)
        else:
            assert slack==add(scale(1-t,add(p,aa)),
                              times(add(c,scale(-1,a)),add((2*t,0),c,a)))
for x in combinations_with_replacement(grid,4):
    m = sum(x)/4
    gap = sum(t*abs(t) for t in x)/4-m*abs(m)
    assert 6-abs(gap)>=0 and (6-abs(gap))**2>=32
    if min(x)>=0:
        assert gap==sum((t-m)**2 for t in x)/4
q = np.array([[1.,0.],[-.5,0.],[-.5,0.],[-.5,0.]]*4)
raw = blocks(lift(q,'power',True),4)
assert raw[0,0]==1/128 and unit(raw)[0,0]>0
assert lift(blocks(q,4),'power',True)[0,0]==-1/512
doc = Path(__file__).with_name('DriftOrderBias.md').read_text()
assert '(3 − 2√2)/4' in doc and '−1/512' in doc and '+1/128' in doc
