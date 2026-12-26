"""Invented quarter-code inputs. Try every offset on the quarter grid."""
from fractions import Fraction as F
from itertools import product
from compatibility import compatible

grid = (0,1,2,3,4,6,865,866,867)
count = 0
for a,b in product(grid,repeat=2):
    expected = {(min(217,max(0,(a+d+2)//4)),min(217,max(0,(b+d+2)//4)))
                for d in range(-868,869)}
    x = F(a,4),F(b,4)
    for k in product((0,1,2,108,216,217),repeat=2):
        assert compatible(x,k) == compatible(x[::-1],k[::-1]) == (k in expected)
        count += 1
assert not compatible((10,10),(10,11))
assert compatible((10,10+F(1,10**14)),(10,11))
print(count,'invented offset cases and boundary checks passed')
