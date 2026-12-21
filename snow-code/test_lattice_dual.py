from fractions import Fraction as F
from itertools import product
import unittest
from lattice_dual import reverse
from test_lattice import exhaustive


class Backwards(unittest.TestCase):
    def test_decisions(self):
        grid = [F(0),F(1,2),F(1),F(2)]
        for x in product([1,2],repeat=3):
            for y in product([1,2],repeat=3):
                for t in (F(0),F(1,3)):
                    for b in [(1,1),(1,2),(2,1),(2,2)]:
                        expected = exhaustive([x,y],t,grid,b)[0]
                        got,n = reverse([x,y],t,b,grid,10)
                        self.assertEqual(got,'yes' if expected else 'no')

    def test_timeout(self):
        grid = [F(0),F(1),F(2)]
        self.assertEqual(reverse([[1,1]],F(0),[1],grid,1),('unknown',1))


if __name__=='__main__':
    unittest.main()
