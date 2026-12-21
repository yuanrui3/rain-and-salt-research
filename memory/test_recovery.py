"""Invented readings and responses only."""
from fractions import Fraction as F
from itertools import combinations
import unittest
import numpy as np
from recovery import tables,grid,D
from recovery_score import charges,scores


class Recovery(unittest.TestCase):
    def test_direct(self):
        for j in (0,1,10,D-1):
            self.assertEqual(grid(F(2*j+1,2*D)),j+1)
            self.assertEqual(grid(F(4*j+1,4*D)),j)
        self.assertEqual(grid(1.),D)
        nights = [((0,0),(F(1,4*D),F(1,2*D))),((F(D-1,D),1),(1,1))]
        cuts,changes,groups = tables(nights,[2])
        self.assertEqual(cuts,[1,D])
        self.assertEqual(changes,[2,1,2])
        self.assertEqual(groups,[({0},{1},{0,1}),({1},set(),{1})])

    def test_none(self):
        cuts,changes,groups = tables([((0,0),(F(1,4*D),)*2)],[1])
        self.assertEqual((cuts,changes),([],[0]*3))
        self.assertTrue(all(g==({0},set(),{0}) for g in groups))

    def test_minimum(self):
        pairs = list(combinations(range(5),2))
        for subset in combinations(pairs,3):
            data = [((F(a,D),)*2,(F(b,D),)*2) for a,b in subset]
            cuts,_,_ = tables(data,[1])
            want = min(n for n in range(5) for c in combinations(range(1,5),n)
                       if all(any(a<k<=b for k in c) for a,b in subset))
            self.assertEqual(len(cuts),want)

    def test_cost(self):
        rows = np.array([[[.1,.7],[.3,.1]],[[.8,.3],[.8,.3]],[[.7,.8],[.6,.5]]])
        a = charges(rows)
        np.testing.assert_allclose(a[:,0],[.4,0,.1],atol=1e-14)
        np.testing.assert_allclose(a[1],0,atol=1e-14)
        np.testing.assert_allclose(a,charges(rows[:,::-1]),atol=1e-14)
        np.testing.assert_allclose(a,charges(rows[:,:,::-1]),atol=1e-14)
        np.testing.assert_allclose(scores(a,({0},{2},{0,2}))[2],a.mean(axis=0),atol=1e-14)
        np.testing.assert_allclose(scores(a,(set(),set(),set())),0)


if __name__=='__main__':
    unittest.main()
