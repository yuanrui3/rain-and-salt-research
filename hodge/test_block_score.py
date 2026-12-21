"""Synthetic geometry, controls and strict decisions. No original film input."""
import unittest
import numpy as np
import block_score as s


class Score(unittest.TestCase):
    def test_static(self):
        uv = np.random.default_rng(55).normal(size=(221,2))*.1
        normals = np.column_stack((uv,np.ones(221)))
        normals /= np.linalg.norm(normals,axis=1,keepdims=True)
        film = np.column_stack((normals,np.full(221,.3)))
        rows = list(s.measure(2,'example',np.stack((film,film))))
        self.assertEqual(len(rows),1+3*16*5+2*16)
        for r in rows:
            if r[0]=='normal':
                self.assertEqual(float(r[7]),0.)
            if r[0]=='light':
                self.assertEqual((float(r[-3]),float(r[-1])),(0.,0.))
            if r[0]=='decision':
                self.assertEqual(r[-5:],('fail','tie','tie','tie','tie'))

    def test_exchange(self):
        rng = np.random.default_rng(553)
        normal = rng.normal(size=(2,221,3))*.05
        normal[...,2] = 1
        normal /= np.linalg.norm(normal,axis=2,keepdims=True)
        rough = rng.uniform(.2,.6,(2,221))
        target,_ = s.light(normal,rough)
        for mode in ('Chart','Linear'):
            # Compare response signs under a simultaneous label exchange on
            # both the full precision and decoded fields, without re-encoding.
            data = s.codec.encode(normal,mode,(3,2))
            _,decoded = s.codec.decode(data,mode,(3,2))
            pred,_ = s.light(decoded,rough)
            for mm in (0,5):
                v = s.scores(target,pred,mm)
                w = s.scores(target[::-1],pred[::-1],mm)
                s.audit(target,pred,mm,v)
                for k in s.GROUPS:
                    self.assertGreater(v[k][2],0)
                    np.testing.assert_allclose(w[k],v[k],rtol=0,atol=1e-13)

    def test_layout_decision(self):
        values = {}
        for origin in s.codec.ORIGINS:
            for mode,e in zip(s.codec.MODES,(2e-12,0.,1e-12),strict=True):
                d = {k:(1.,2.,e) for k in s.KEYS}
                if origin==(0,1) and mode=='Linear':
                    d[5,'outside'] = (1.,2.,4e-12)
                values[mode,origin] = None,None,None,d
        tests = list(s.outcomes(values))
        self.assertEqual(sum(r[4]=='pass' for r in tests),15)
        self.assertEqual(tests[1][4:],('fail','win','win','win','loss'))
        self.assertEqual(tests[16][4:],('fail','tie','tie','tie','tie'))


if __name__=='__main__':
    unittest.main()
