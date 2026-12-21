"""No training input. Compare with all subsets of breaks between observed values."""
from bisect import bisect_right
from fractions import Fraction
from itertools import product,combinations
from random import Random
import unittest

from stable import count,greedy,solve
from stable_audit import audit,lower_bound


def brute(nights):
    choices = sorted({x for pair in nights for h in pair for x in h})[1:]
    outcomes = []
    for k in range(len(choices)+1):
        for cuts in combinations(choices,k):
            f = lambda x: sum(t<=x for t in cuts)
            if all(f(x)==f(y) for pair in nights for x,y in pair):
                outcomes.append((k,{i for i,(a,b) in enumerate(nights) if f(a[0])==f(b[1])}))
    forced = set.intersection(*(ids for _,ids in outcomes))
    return forced,min(k for k,ids in outcomes if ids==forced)


class Test(unittest.TestCase):
    def check(self,nights):
        sizes,direct,forced,cuts = solve(nights)
        self.assertEqual((sizes,direct,forced,len(cuts)),audit(nights))
        self.assertEqual((forced,len(cuts)),brute(nights))
        self.assertEqual(count(nights,lambda x:bisect_right(cuts,x)),(0,0,len(forced),len(forced)))

    def test_bridge(self):
        nights = [((0,.25),(.5,.75)),((.25,.5),(1,1))]
        self.check(nights)
        self.assertEqual(solve(nights),([3,1],set(),{0},[1]))
        self.assertEqual(solve(nights[:1]),([1,1],set(),set(),[.5]))
        self.assertEqual(count(nights,lambda x:int(2*x)),(1,1,0,0))
        self.assertEqual(greedy([(0,.5),(.25,1),(.5,1)]),[.5,1])

    def test_no_shared_readings(self):
        nights = [((0,.25),(.5,.75)),((.125,.625),(1,1))]
        self.check(nights)
        self.assertEqual(solve(nights),([3,1],set(),{0},[1]))
        self.assertEqual(count(nights,lambda x:int(x in (.5,.75,1))),(0,0,0,0))

    def test_all(self):
        for z in product([0.,.5,1.],repeat=8):
            self.check([(z[:2],z[2:4]),(z[4:6],z[6:])])

    def test_more(self):
        rng = Random(712)
        for _ in range(60):
            nights = [[(rng.randrange(9)/8,rng.randrange(9)/8) for j in range(2)] for i in range(6)]
            self.check(nights)
            self.assertEqual(solve(nights),solve([[h[::-1] for h in pair[::-1]] for pair in nights]))

    def test_guard(self):
        for bad in ([],[[(0,1)]],[[(0,0),(0,2)]],[[(0,1),(0,float('nan'))]]):
            with self.assertRaises(ValueError):
                solve(bad)
        with self.assertRaises(ValueError):
            greedy([(0,0)])

    def test_units(self):
        rows = [((0.,.5),(.75,0.)),((.125,.5),(0.,.25))]
        self.assertEqual(lower_bound(rows,[0]),Fraction(5,16))
        self.assertEqual(lower_bound(rows,[0,1]),Fraction(11,32))
        self.assertEqual(lower_bound(rows,[]),0)


if __name__=='__main__':
    unittest.main()
