"""Constructed history checks, without optical source access."""
from fractions import Fraction as F
from itertools import combinations,product
from math import inf
import unittest

from trend import study,score,verify


def triple(v,band=2):
    row = [(0,0)]*3
    row[band] = v
    return row


def direct(vals,temps,flags):
    errors = []
    for i,j in combinations(range(len(vals)),2):
        if flags[i]!=flags[j] or vals[i]==vals[j]:
            continue
        d = abs(temps[i]-temps[j])
        errors.append(F(abs(vals[i]-vals[j]),d) if d else inf)
    return max(errors,default=F(0))


class TestTrend(unittest.TestCase):
    def test_constant_and_singleton(self):
        self.assertEqual(study([triple((2,3))]*4,[0,1,2,3]),(0,3,0,0,0,2,0))
        self.assertEqual(study([triple((7,7)),triple((2,3))],[1,1]),(1,0,0,0,0,0,0))
        with self.assertRaises(ValueError):
            study([triple((0,0))],[1])

    def test_tie(self):
        for band in range(3):
            rows = [triple((v,v),band) for v in [100,0,3,0]]
            # A flat visit is coded as a non-rise. Of two rotations, one
            # merges the conflict and the other frees it at a positive slope.
            self.assertEqual(study(rows,[0,1,1,2]),(1,2,inf,0,0,0,2))
            self.assertEqual(study(rows,[1,1,1,1]),(3,0,inf,inf,0,2,0))

    def test_exact(self):
        rows = [triple(x) for x in [(0,1),(0,5),(4,5)]]
        self.assertEqual(score(rows,[0,1,2],[1,1,1])[:2],(F(3,2),F(3,2)))
        with self.assertRaises(AssertionError):
            verify(rows,[0,1,2],[1,1,1],F(0),None)
        with self.assertRaises(AssertionError):
            verify(rows,[0,1,2],[1,1,1],F(5,2),(0,2,2))

    def test_grid(self):
        intervals = [(0,0),(0,1),(1,2),(2,2)]
        for box in product(intervals,repeat=3):
            rows = [triple(x) for x in box]
            for temps in ([2,0,1],[1,1,0]):
                candidates = list(product(*[[F(v,2) for v in range(2*a,2*b+1)] for a,b in box]))
                def brute(f):
                    return min(direct(v,temps,f) for v in candidates)
                ref = brute([0]*3)
                for flags in product((0,1),repeat=3):
                    limits = [brute(flags[i:]+flags[:i]) for i in range(3)]
                    a,b,c = limits
                    expected = (ref,a,int(b<a)+int(c<a),int(b==a)+int(c==a),int(b>a)+int(c>a))
                    self.assertEqual(score(rows,temps,flags),expected)


if __name__=='__main__':
    unittest.main()
