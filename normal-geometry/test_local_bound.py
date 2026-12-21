from fractions import Fraction as F
from itertools import product
from random import Random
import unittest
from local_bound import certified,propose,response


class Local(unittest.TestCase):
    def check(self,m,exact=None):
        t,b,p = propose(m)
        self.assertTrue(certified(m,t,b))
        w = response(m,p)
        self.assertLessEqual(b,w)
        self.assertLessEqual(w-b,F(1,10**9)*max(map(abs,m)))
        if exact is not None:
            self.assertLessEqual(b,exact)
            self.assertLessEqual(exact,w)
        for i,j in product(range(-3,4),repeat=2):
            if i*i+j*j<=9:
                self.assertGreaterEqual(response(m,(F(i,3),F(j,3))),b)

    def test_boundary(self):
        self.check((0,0,2,0,0,4),2)
        self.check((-1,0,-1,0,0,1),0)
        self.check((3,0,3,0,0,-5),-5)
        self.check((0,0,0,-1,0,0),-1)
        self.check((0,)*6,0)
        self.check((1,0,1,0,0,1),1)
        self.check((1,0,1,F(-1,2),0,F(1,4)),0)

    def test_irregular(self):
        rng = Random(233)
        for _ in range(60):
            self.check(tuple(F(rng.randint(-50,50),1<<80) for _ in range(6)))

    def test_reject(self):
        self.assertFalse(certified((1,0,1,0,0,1),-1,0))
        self.assertFalse(certified((0,0,0,1,0,0),0,0))
        self.assertFalse(certified((1,1,1,1,-1,1),0,0))
        self.assertFalse(certified((1,0,1,0,0,1),0,F(1001,1000)))
        self.assertFalse(certified((1.,0,1,0,0,1),0,0))
        with self.assertRaises(ValueError):
            response((0,)*6,(1,1))


if __name__=='__main__':
    unittest.main()
