from fractions import Fraction as F
import unittest
import numpy as np
from width_score import describe
from width import certificate,restrict,value,loss,difference,LEFT,RIGHT


class Width(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(describe(()),(0,0,'0','-','0'))
        self.assertEqual(certificate((-1,))[:2],(True,True))
        self.assertEqual(certificate((0,-1))[:2],(True,False))
        for x in (LEFT,RIGHT,F(1,2)):
            p = (-x*x,2*x,-1)
            narrow,full,roots,signs = certificate(p)
            self.assertFalse(narrow or full)
            self.assertEqual(signs,(-1,-1))
            self.assertEqual(roots[0][2],2)
        r = LEFT-F(1,2**32)
        self.assertEqual(certificate((r,-1))[:2],(True,False))
        self.assertEqual(certificate((r+F(1,2**31),-1))[:2],(False,False))

    def test_reversal(self):
        # The two interval endpoints favour Area. A narrow region in the
        # middle favours Original and excludes a uniform win.
        p = (F(-2499,10000),1,-1)
        self.assertTrue(value(p,LEFT)<0 and value(p,RIGHT)<0)
        self.assertEqual(certificate(p)[3],(-1,1,-1))
        self.assertFalse(certificate(p)[0])
        q = restrict(p,LEFT,RIGHT)
        for i in range(10):
            u = F(i,10)
            self.assertEqual(value(q,u),value(p,LEFT+(RIGHT-LEFT)*u))

    def test_constant_driver(self):
        from width_score import run,ORIGINS
        source = np.empty((2,221,4))
        source[:] = (0.,0.,1.,.3)
        values = {('toy',o,m):(0,)*8 for o in ORIGINS for m in ('Area','Original')}
        decisions = {('toy',o,'Original'):('tie',)*4 for o in ORIGINS}
        rows = list(run('toy',source,(values,decisions)))
        self.assertEqual(len(rows),32)
        self.assertTrue(all(r[4:]==('tie',)*4+(0,0,'0','-','0') for r in rows))
        values['toy',(0,0),'Area'] = (0,)*4+(1.,)*4
        with self.assertRaises(AssertionError):
            next(run('toy',source,(values,decisions)))

    def test_light(self):
        rng = np.random.default_rng(11)
        a,b = rng.uniform(0,.8,(2,2,17,13,4))
        p = loss(a,b)
        self.assertEqual(len(p),5)
        self.assertEqual(loss(a[::-1],b[::-1]),p)
        self.assertEqual(loss(b,a),p)
        self.assertEqual(difference(p,p),())
        self.assertEqual(loss(b,b),())
        a[:] = 0
        a[1] = .5
        self.assertEqual(loss(a,a*0),(F(1,4),))
        with self.assertRaises(ValueError):
            loss(a[:,1:],b)


if __name__=='__main__':
    unittest.main()
