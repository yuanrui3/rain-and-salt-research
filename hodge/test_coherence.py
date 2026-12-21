import unittest
from itertools import product
import numpy as np
from coherence import components,moments,decision,weights,membership
from coherence_score import summary


class Examples(unittest.TestCase):
    def test_signs(self):
        r = np.random.default_rng(123)
        a = r.normal(size=(6,6))
        a = a+a.T
        for ids in (np.arange(6),np.array([1,5,5,1,4,5]),np.zeros(6,dtype=int)):
            ys = []
            groups = sorted(set(ids.tolist()))
            for signs in product((-1,1),repeat=len(groups)):
                v = np.array([signs[groups.index(i)] for i in ids])
                ys.append(v@a@v)
            np.testing.assert_allclose(moments(a,ids),[np.mean(ys),np.std(ys)],atol=1e-13)
        with self.assertRaises(ValueError):
            moments(np.triu(a),np.arange(6))

    def test_patterns(self):
        # Same response energy, opposite sign at one neighbouring site.
        a = np.zeros((221,2))
        a[[13*3+3,13*4+3]] = 1
        b = a.copy()
        b[13*4+3] = -1
        across = summary(a,b,(0,0))
        within = summary(a,b,(1,0))
        self.assertEqual(across[:3],(0,0,0))
        self.assertEqual(within[3],0)
        self.assertGreater(across[3],0)
        self.assertEqual(across[3],within[2])
        self.assertEqual(across[6],across[7])
        self.assertEqual(within[7],0)
        self.assertEqual(decision(-1e-16),'tie')

    def test_constructed_archive(self):
        from coherence_score import run,s
        rng = np.random.default_rng(622)
        xyz = rng.normal(size=(2,221,3))*.06
        xyz[...,2] = 1
        xyz /= np.linalg.norm(xyz,axis=-1,keepdims=True)
        source = np.concatenate((xyz,rng.uniform(.3,.5,(2,221,1))),axis=2)
        prior = {}
        for row in s.measure(8,'fixture',source):
            if row[0]=='light' and row[3]!='Arc':
                prior[row[2],row[3],row[4:6],row[6],row[7]] = float(row[-1])
        results = list(run('fixture',source,prior))
        self.assertEqual(len(results),32)
        self.assertTrue(all(len(row)==18 for row in results))
        prior['fixture','Linear',(0,0),0,'plane'] += .01
        with self.assertRaises(AssertionError):
            next(run('fixture',source,prior))

    def test_all_origins(self):
        r = np.random.default_rng(44)
        a,b = r.normal(size=(2,221,4))*.03
        for o in product(range(4),repeat=2):
            self.assertEqual(len(set(membership(o))),20)
            vals = summary(a,b,o)
            rev = summary(b,a,o)
            np.testing.assert_allclose(np.negative(vals[:6]),rev[:6],atol=1e-16)
            np.testing.assert_allclose(vals[6:],rev[6:],atol=1e-16)
        self.assertTrue((weights(0)@np.arange(221)==np.arange(221).reshape(17,13)[1:-1,1:-1].ravel()).all())


if __name__=='__main__':
    unittest.main()
