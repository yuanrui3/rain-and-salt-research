"""Independent enumeration of all subsets on short, invented logs."""
from fractions import Fraction as F
from itertools import combinations,product
from math import inf
from random import Random
import unittest
from skip import study,summary
from skip_block import block


def brute(t,rows):
    def score(deleted):
        saved = {}
        prev = 0
        for i in range(1,len(t)):
            if i in deleted:
                continue
            saved[i] = (True,t[i]>t[prev],t[i]>t[i-1])
            prev = i
        limits = [0,0,0]
        for i,j in combinations(saved,2):
            for (u,v),(w,z) in zip(rows[i],rows[j]):
                gap = max(0,u-z,w-v)
                if gap:
                    rate = inf if t[i]==t[j] else F(gap,abs(t[i]-t[j]))
                    for k in range(3):
                        if saved[i][k]==saved[j][k]:
                            limits[k] = max(limits[k],rate)
        return limits
    base,flag,_ = score(())
    totals = [0,0,0]
    best = None
    for k in range(len(t)-1):
        for deleted in combinations(range(1,len(t)-1),k):
            results = score(deleted)
            if k==1:
                totals = [n+(r==base) for n,r in zip(totals,results)]
            if results[1]==base and best is None:
                best = deleted
    return base,flag,tuple(totals),best


def boxes(y):
    return [[(F(v),F(v)),(0,1),(0,2)] for v in y]


class Skips(unittest.TestCase):
    def check(self,t,r):
        got = study(t,r)
        self.assertEqual(got,brute(t,r))
        self.assertEqual(got[-1],block(t,r))
        if got[-1] is not None:
            self.assertLessEqual(summary(got[-1])[1],1)
        return got

    def test_fixtures(self):
        self.assertEqual(self.check([0,1,1],boxes([0,0,2])),(inf,0,(0,0,0),None))
        self.assertEqual(self.check([1,1,1],boxes([0,0,2])),(inf,inf,(0,0,0),()))
        self.assertEqual(self.check([0,1,2,3],boxes([0,1,1,1])),(0,0,(2,2,2),()))
        self.assertEqual(self.check([1,0,1,1],boxes([0,0,0,1]))[-1],(1,))
        self.assertEqual(self.check([1,0,0,1,1],boxes([0,0,0,0,1]))[-1],(1,2))
        self.assertEqual(summary((1,2,5,7,8,9)),(6,3,3,'1,2,5,7,8,9'))

    def test_exhaustive(self):
        for t in product(range(2),repeat=5):
            for y in product(range(2),repeat=4):
                self.check(t,boxes((0,)+y))

    def test_three_bands(self):
        rng = Random(112)
        for n in range(4,10):
            for trial in range(10):
                t = [rng.randrange(9) for _ in range(n)]
                rows = [[tuple(sorted([rng.randrange(10),rng.randrange(10)]))
                         for _ in range(3)] for _ in t]
                self.check(t,rows)


if __name__=='__main__':
    unittest.main()
