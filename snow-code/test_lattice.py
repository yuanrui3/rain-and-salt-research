"""Compare against explicit enumeration of every monotone curve on tiny grids."""
from itertools import combinations_with_replacement,product
from fractions import Fraction as F
from random import Random
import unittest

from lattice import half_grid,search
from lattice_dual import verify_search
from validate_source import half


def exhaustive(rows,t,grid,first):
    initial = overall = False
    for middle in combinations_with_replacement([x for x in grid if x<=1],len(rows[0])-2):
        q = (0,)+middle+(1,)
        valid = []
        for r in rows:
            valid.append({b for b,g in product(grid,repeat=2)
                          if all(abs(b+g*p-y)<=t*y for p,y in zip(q,r))})
        initial |= all(x in group for x,group in zip(first,valid))
        overall |= all(valid)
    return initial,overall


class Lattice(unittest.TestCase):
    def compare(self,rows,t,grid,first):
        a,b,n,steps,w = search(rows,t,grid,first)
        self.assertNotIn('unknown',(a,b))
        self.assertEqual(verify_search(rows,t,first,grid)[:3],(a,b,n))
        self.assertEqual((a=='yes',b=='yes'),exhaustive(rows,t,grid,first))
        self.assertGreaterEqual(steps,n)
        if b=='yes':
            curve,pars = w
            self.assertEqual((curve[0],curve[-1]),(0,1))
            self.assertEqual(curve,sorted(curve))
            self.assertTrue(all(x in grid for x in curve))
            for (base,gain),r in zip(pars,rows):
                self.assertIn(base,grid)
                self.assertIn(gain,grid)
                self.assertTrue(all(abs(base+gain*q-v)<=t*v for q,v in zip(curve,r)))
        else:
            self.assertIsNone(w)

    def test_complete(self):
        grid = tuple(map(F,[0,1,2]))
        for x,y in combinations_with_replacement(product([1,2,3],repeat=3),2):
            for t in (F(0),F(1,3)):
                self.compare([x,y],t,grid,[1,1])

    def test_fractional(self):
        grid = tuple(map(F,[0,F(1,4),F(1,2),1,2]))
        rng = Random(1990)
        for k in range(90):
            rows = [[F(rng.randrange(1,9),4) for _ in range(4)] for _ in range(3)]
            if k%2:
                for r in rows:
                    r.sort()
            self.compare(rows,F(k%5,10),grid,[rng.choice(grid) for _ in rows])

    def test_budget(self):
        grid = tuple(map(F,[0,1,2]))
        self.assertEqual(search([[1,2]],F(0),grid,[1],1)[:4],('unknown','unknown',1,1))
        self.assertEqual(search([[1,2]],F(0),grid,[0],1)[:4],('no','unknown',1,1))
        self.assertEqual(search([[1,2]],F(0),grid,[0],3)[:4],('no','yes',2,3))
        self.assertEqual(search([[1,1]],F(0),grid,[1],1)[:4],('yes','yes',1,1))

    def test_grid(self):
        raw = b''.join(n.to_bytes(2,'little') for n in range(31*1024))
        self.assertEqual(half_grid(),tuple(half(raw)))


if __name__=='__main__':
    unittest.main()
