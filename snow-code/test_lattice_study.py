"""Full half-grid examples with an analytic baseline obstruction."""
from fractions import Fraction as F
import unittest
from lattice import half_grid
from lattice_study import evaluate


class Analytic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = half_grid()

    def test_baseline(self):
        # The first reading fixes the baseline from below. The second
        # caps that same baseline from above because the curve cannot fall.
        upper = F(101,100)
        allowed = max(x for x in self.grid if x<=upper)
        self.assertEqual(allowed,F(517,512))
        for n,fixed,overall in [(190,'no','yes'),(195,'yes','yes'),(200,'no','no')]:
            first = 1+F(n,10000)
            required = first*F(99,100)
            self.assertLessEqual(required,upper)
            self.assertEqual(required<=allowed,overall=='yes')
            rows = [[first,1,1,1,1,1,2]]*3
            orig,a,b,count,effort,error,*back = evaluate(rows,self.grid)
            self.assertGreater(orig,F(1,100))
            self.assertEqual((a,b),(fixed,overall))
            self.assertEqual(back[:3],[a,b,count])
            if b=='yes':
                self.assertLessEqual(error,F(1,100))
            else:
                self.assertEqual(error,'-')

    def test_original_fallback(self):
        rows = [[1]*3+[2]*4]*3
        orig,a,b,count,effort,error,*back = evaluate(rows,self.grid,1)
        self.assertEqual((a,b,count,effort),('unknown','original',1,1))
        self.assertEqual(orig,error)
        self.assertLessEqual(error,F(1,100))

    def test_constant(self):
        self.assertEqual(evaluate([[1]*7]*3,self.grid)[:6],(0,'yes','yes',1,1,0))


if __name__=='__main__':
    unittest.main()
