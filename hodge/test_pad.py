"""Test replicated edges on invented arrays only."""
from fractions import Fraction as F
import unittest
import numpy as np
import pad
import pad_score


class Padding(unittest.TestCase):
    def test_flip(self):
        values = np.tile([0,.06,.13,.13],4)
        valid = np.tile([True,True,True,False],4)
        for mask,winner in ((valid,34),(np.ones(16,bool),33)):
            result = pad.choose(values,mask)
            self.assertEqual(result[:2],bytes((winner,0)))
            # Exact losses for the four candidates, independently of packing.
            def loss(a,b):
                p = ([F(i*a,7*255) for i in range(8)] if a else
                     [F(i*b,5*255) for i in range(6)]+[F(1)])
                return sum(min((F(str(x))-v)**2 for v in p) for x in values[mask])
            for a,b in ((33,0),(34,0),(0,33),(0,34)):
                if (a,b)!=(winner,0):
                    self.assertLess(loss(winner,0),loss(a,b))

    def test_masks(self):
        for origin in pad.codec.ORIGINS:
            sites = []
            for k in range(20):
                ids,valid = pad.indices(origin,k%5,k//5)
                sites.extend(ids[valid])
                self.assertEqual(set(ids),set(ids[valid]))
                if set(origin)<={0,3}:
                    copies = np.unique(ids,return_counts=True)[1]
                    self.assertTrue((copies==copies[0]).all())
            self.assertEqual(sorted(sites),list(range(221)))

    def test_geometry(self):
        rng = np.random.default_rng(864)
        xyz = rng.normal(size=(2,221,3))*.05
        xyz[...,2] = 1.
        xyz /= np.linalg.norm(xyz,axis=-1,keepdims=True)
        source = np.concatenate((xyz,np.full((2,221,1),.31)),axis=-1)
        for mode in ('Linear','Chart'):
            for origin in ((0,0),(3,3),(1,2)):
                counts,rows = pad_score.evaluate(source,mode,origin)
                if origin==(1,2):
                    self.assertTrue(0<counts[0]<=80 and 0<counts[1]<=144)
                else:
                    self.assertEqual(counts,(0,0,0))
                self.assertEqual(len(rows),2)
                self.assertTrue(all(len(row)==4 for row in rows))
        source[1] = source[0]
        counts,rows = pad_score.evaluate(source,'Linear',(2,1))
        self.assertTrue(all(v==0 for row in rows for v in row.values()))


if __name__=='__main__':
    unittest.main()
