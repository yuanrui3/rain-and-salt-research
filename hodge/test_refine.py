import unittest
from itertools import product
import numpy as np
import refine as r
from refine_score import bits,evaluate


class Refinement(unittest.TestCase):
    def test_bytes(self):
        base = bytes(672)
        for o,c in product(r.codec.ORIGINS,(0,1)):
            pos,shift = r.addresses(o,c)
            current = bytearray(base)
            for p,q in zip(pos,shift,strict=True):
                r.replace(current,p,q,7)
            self.assertEqual(bits(base,current,o),221)
        current = bytearray(base)
        r.replace(current,352,0,4)
        with self.assertRaises(AssertionError):
            bits(base,current,(1,1))
        current[352] = 1
        with self.assertRaises(AssertionError):
            bits(base,current,(0,0))

    def test_exact_loss(self):
        rng = np.random.default_rng(105)
        e = rng.normal(size=(221,3))*.02
        for mode in ('Site','Area'):
            g = r.matrix(mode)
            for i in (0,1,14,85,220):
                trial = rng.normal(size=(8,3))*.02
                trial[0] = e[i]
                losses = []
                for value in trial:
                    altered = e.copy()
                    altered[i] = value
                    losses.append(r.objective(altered,mode)-r.objective(e,mode))
                good = np.ones(8,bool)
                good[np.argmin(losses)] = False
                pick,step = r.select(e,trial,good,g,i)
                losses = np.where(good,losses,np.inf)
                self.assertAlmostEqual(step,min(0,min(losses)),places=15)
                self.assertEqual(pick,int(np.argmin(losses)) if min(losses)<-1e-18 else None)

    def test_fields(self):
        rng = np.random.default_rng(17)
        ref = rng.normal(size=(2,221,3))*.13
        ref[...,2] = 1
        ref /= np.linalg.norm(ref,axis=2,keepdims=True)
        rough = np.full((2,221,1),.33)
        for o in ((0,0),(1,3),(3,1),(3,3)):
            rows = evaluate(np.concatenate((ref,rough),axis=2),o)
            self.assertLess(rows['Area'][3],rows['Original'][3])
            self.assertGreater(rows['Area'][0],0)
        ref[:] = [0,0,1]
        for row in evaluate(np.concatenate((ref,rough),axis=2),(2,2)).values():
            self.assertEqual(row[:4],(0,0.,0.,0.))

    def test_direct_selector_replay(self):
        # Independent scalar BC5 reader, no packed palette arrays, and a
        # fresh full loss for each of 8 choices at every coordinate.
        from block_reader import site
        rng = np.random.default_rng(9807)
        ref = rng.normal(size=(2,221,3))*.07
        ref[...,2] = 1
        ref /= np.linalg.norm(ref,axis=2,keepdims=True)
        o = 2,1
        raw = r.codec.encode(ref,'Linear',o)
        for mode in ('Area','Site'):
            current = bytearray(raw)
            def error(i):
                a,b = np.asarray(site(current,'Linear',o,i))
                return (b-a)-(ref[1,i]-ref[0,i])
            e = np.stack([error(i) for i in range(len(ref[0]))])
            for c in range(2):
                for i in range(221):
                    x,y = i//13+2,i%13+1
                    first = 8*(336+16*(1+x//4+5*(y//4))+8*c+2)
                    first += 3*(4*(y%4)+x%4)
                    def write(index):
                        for j in range(3):
                            p,b = divmod(first+j,8)
                            current[p] = (current[p]&~(1<<b))|(((index>>j)&1)<<b)
                    old = bytes(current)
                    previous = r.objective(e,mode)
                    costs = []
                    for k in range(8):
                        write(k)
                        e[i] = error(i)
                        costs.append(r.objective(e,mode))
                    if min(costs)<previous-1e-18:
                        write(costs.index(min(costs)))
                    else:
                        current[:] = old
                    e[i] = error(i)
            self.assertEqual(bytes(current),r.refine(ref,o,mode)[0])

    def test_mask(self):
        e = np.ones((221,3))
        trial = np.zeros((8,3))
        good = np.array([False,False,True,True,True,True,True,True])
        pick,_ = r.select(e,trial,good,r.matrix('Area'),3)
        self.assertEqual(pick,2)


if __name__=='__main__':
    unittest.main()
