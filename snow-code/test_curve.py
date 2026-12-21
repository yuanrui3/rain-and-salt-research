import unittest
from fractions import Fraction as Q
from itertools import permutations
from curve import solve
from verify import check


class TestCurve(unittest.TestCase):
    def trial(self, rows, expected, t=Q(0)):
        ok,w = solve(rows,t)
        self.assertEqual(ok,expected)
        decoded = check(rows,t,ok,w)
        with self.assertRaises(AssertionError):
            check(rows,t,ok,[0]*len(w))
        return decoded

    def test_affine(self):
        rows = [[1,2,5],[2,2,2],[10,12,18]]
        for perm in permutations(rows):
            curve,_ = self.trial(perm,True)
            self.assertEqual(curve,[0,Q(1,4),1])

    def test_incompatible(self):
        for perm in permutations([[1,1,2],[1,2,2],[3,3,3]]):
            self.trial(perm,False)
            self.trial(perm,False,Q(1,100))

    def test_tie(self):
        _,params = self.trial([[11,9],[22,18]],True,Q(1,10))
        self.assertEqual(params,[(Q(99,10),0),(Q(99,5),0)])
        self.trial([[11,9]],False,Q(99,1000))

    def test_exact_threshold(self):
        # The middle point's largest possible normalized position in
        # the first row is 2t/(1-t). The second row's smallest position
        # is 1-4t/(1+t). They meet when t²-6t+1=0.
        for n in range(34):
            t = Q(n,100)
            self.trial([[1,1,2],[1,2,2]],t*t-6*t+1<=0,t)

    def test_invalid(self):
        for rows in ([],[[1]],[[1,2],[1,2,3]],[[0,1]]):
            with self.assertRaises(ValueError):
                solve(rows,Q(0))


if __name__=='__main__':
    unittest.main()
