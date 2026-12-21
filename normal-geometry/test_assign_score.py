from fractions import Fraction as F
from random import Random
import unittest

from assign_score import classify,project,aggregate,decimal_check,table,U
from fixed_matrix import OutsideCap
from assign_check import verify


class Assignment(unittest.TestCase):
    def trial(self,paths,den=1,tol=F(0)):
        rows = list(classify(paths,den,tol))
        verify(paths,den,tol,rows)
        return rows

    def test_exact(self):
        # 3/2 in each path equals the threshold and cannot certify either sign.
        for sign in (-1,1):
            path = [(3*sign,4*sign)]
            rows = self.trial([path,path],2,F(3,2))
            self.assertEqual(rows[0][-1],'unresolved')
            self.assertEqual(rows[1][-1],'positive' if sign>0 else 'negative')
            self.assertEqual(self.trial([path,path],2,F(7,4))[1][-1],rows[1][-1])

    def test_sites(self):
        paths = [[(0,2),(0,-3)],[(0,-3),(0,2)]]
        self.assertEqual(self.trial(paths)[1][-3:],(None,None,'unresolved'))
        self.assertEqual(self.trial([paths[0]]*2)[1][-3:],(1,2,'mixed'))
        self.assertEqual(table([(3,5),(4,1)]),[7,9,4,6])

    def test_masks(self):
        rng = Random(628)
        for n in (1,2,3,5,7,9,16):
            paths = [[(rng.randrange(-8,9),rng.randrange(-8,9)) for _ in range(n)]
                     for _ in range(2)]
            self.trial(paths,11,F(1,6))

    def test_projection(self):
        flat = [(0,0,1)]*16
        pos = [(3,0,4)]+flat[1:]
        neg = [(-3,0,4)]+flat[1:]
        fields = [[pos,neg,flat,flat],[flat,flat,flat,flat]]
        squared = project(fields)
        totals = aggregate(fields,squared,[0,1])
        self.assertEqual(totals[0],((2*(3*U//5))**2,0))
        self.assertEqual(totals[1:],[(0,0)]*15)
        self.assertEqual(aggregate(fields,squared,[1]),[(0,0)]*16)
        with self.assertRaises(AssertionError):
            decimal_check(fields,[0,1],[(0,0)]*16)
        with self.assertRaises(OutsideCap):
            project([[[(1,0,1)]*16,flat,flat,flat]])

    def test_tampering(self):
        paths = [[(0,2),(0,-3)]]*2
        rows = self.trial(paths)
        for j in range(7):
            altered = list(rows)
            bad = list(rows[1])
            bad[j] = 'unresolved' if j==6 else bad[j]+1
            altered[1] = tuple(bad)
            with self.assertRaises(AssertionError):
                verify(paths,1,F(0),altered)


if __name__=='__main__':
    unittest.main()
