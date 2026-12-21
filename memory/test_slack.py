"""Enumerate every legal placement on tiny integer grids."""
import unittest
from itertools import product
from fractions import Fraction as F
from random import Random
from slack import fit,replay,extrema
from slack_audit import audit
from slack_score import run,folds


class Tables(unittest.TestCase):
    def check(self,ranges,items):
        choices = product(*(range(a,b+1) for a,b in ranges))
        def direct(p):
            return sum(w for a,b,w in items if all(x<=a or x>b for x in p))
        scores = [(direct(p),p) for p in choices]
        low = min(scores)
        high = min(scores,key=lambda t:(-t[0],t[1]))
        self.assertEqual(extrema(ranges,items),(low,high))
        self.assertEqual(audit(ranges,items),(low[0],high[0]))

    def test_edges(self):
        self.assertEqual(fit([(0,3),(0,6),(3,6),(3,3)]),[(1,3),(4,6)])
        for pairs in [[],[(1,3,0)],[(0,3,2),(3,6,1),(1,4,5),(0,6,8),(6,6,9)]]:
            self.check([],pairs)
            self.check([(1,3),(4,6)],pairs)
        self.check([(1,1),(65535,65536)],[(0,1,8),(1,65535,2),(65535,65536,4)])
        # The two individual minima cannot be achieved with one shared cut.
        self.check([(1,2)],[(0,1,1),(1,2,1)])
        self.assertEqual(extrema([(1,2)],[(0,1,1),(1,2,1)])[0][0],1)
        self.assertEqual(extrema([(1,2)],[(0,1,1),(1,2,3)]),((1,(2,)),(3,(1,))))

    def test_random(self):
        r = Random(651)
        for _ in range(200):
            ranges = [(i,i+r.randrange(3)) for i in (1,4,7,10)]
            items = [(*sorted([r.randrange(13),r.randrange(13)]),F(r.randrange(6),7))
                     for j in range(r.randrange(20))]
            self.check(ranges,items)

    def test_pipeline(self):
        data = [((0.,0.),(.5,1.))]*512
        outcomes = [[((0.,.5),(1.,0.))]*512]*2
        result = list(run(data,outcomes))
        self.assertEqual(result[-1],('difference',0,'retain'))
        self.assertEqual(len(result),35)
        self.assertEqual(sorted(i for _,test in folds() for i in test),list(range(512)))
        for line in result:
            if line[0]=='pooled':
                self.assertFalse(any(line[2:]))


if __name__=='__main__':
    unittest.main()
