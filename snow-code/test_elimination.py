"""A two-row oracle using only intervals on the ratio of two gains."""
from fractions import Fraction as F
from itertools import product, combinations_with_replacement
from random import Random
import unittest

from curve import solve
from verify import check


def pair(x,y,t):
    # Prefix lower and suffix upper envelopes are equivalent to monotonicity.
    def envelope(row):
        return [(max(row[:j+1])*(1-t),min(row[j:])*(1+t)) for j in range(len(row))]
    X,Y = map(envelope,(x,y))
    if any(l>u for l,u in X+Y):
        return False
    if any(r[-1][0]<=r[0][1] for r in [X,Y]):
        return True
    # Both rows must vary. Relate decoded values by y = slope*x + intercept.
    # At fixed positive slope, the two intervals for x must intersect at
    # each column. The extrema of these intersections are nondecreasing.
    # Eliminate the common intercept by testing every lower/upper pair.
    lo,hi = F(0),None
    for i,j in product(range(len(x)),repeat=2):
        a = X[j][0]-X[i][1]
        b = Y[j][1]-Y[i][0]
        # slope * a <= b
        if a<0:
            lo = max(lo,b/a)
        elif a>0:
            hi = b/a if hi is None else min(hi,b/a)
        elif b<0:
            return False
    return hi is None or (hi>0 and lo<=hi)


class Elimination(unittest.TestCase):
    def compare(self,x,y,t):
        expected = pair(x,y,t)
        valid,w = solve([x,y],t)
        check([x,y],t,valid,w)
        self.assertEqual(valid,expected,(x,y,t))

    def test_all_short(self):
        for x,y in combinations_with_replacement(product([1,2,3],repeat=3),2):
            for t in [F(0),F(1,5),F(1,3)]:
                self.compare(x,y,t)

    def test_seven(self):
        rng = Random(7712)
        for i in range(150):
            x,y = [[100+10*j+rng.randrange(21) for j in range(7)] for _ in range(2)]
            self.compare(x,y,F(1+i%8,100))


if __name__=='__main__':
    unittest.main()
