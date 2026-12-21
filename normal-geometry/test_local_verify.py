from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from types import SimpleNamespace
from unittest.mock import patch
import sys
import unittest
import numpy as np
import local_score as score
from local_verify import check,validate,eliminate
from local_replay import replay


class Proof(unittest.TestCase):
    def test_zero_pivots(self):
        eliminate(((0,0,0),(0,1,2),(0,2,4)))
        for bad in [((0,1),(1,1)),((1,-2),(-2,1)),((1,1,1),(1,1,-1),(1,-1,1))]:
            with self.assertRaises(AssertionError):
                eliminate(bad)

    def test_tamper(self):
        q = (0,0,2,0,0,4)
        check(q,1,2,2,1,0)
        for args in [(1,-1,0,1,0),(1,2,3,1,0),(1,2,2,1,1)]:
            with self.assertRaises(AssertionError):
                check(q,*args)

    def test_synthetic(self):
        flat = np.zeros((164,4,16,3),dtype=np.float64)
        flat[...,2] = 1
        low,high = flat.copy(),flat.copy()
        for j in range(16):
            field = high if j%2 else low
            field[30,0,j] = (3,0,4)
            field[30,1,j] = (-3,0,4)
        def observations():
            for arm,x in [('main',low),('both',high)]:
                yield arm,'byte',x,x
                yield arm,'continuous',flat,flat
        common,sites = {},{}
        power = F((2*(3*score.U//5))**2,164*score.U**2)
        for f in ('byte','continuous'):
            for g in ('all','omit30'):
                for k in (0,1):
                    common[f,g,k] = (0,)*6
                    for j in range(16):
                        v = (1 if j%2 else -1)*power/2 if (f,g)==('byte','all') else F(0)
                        sites[f,g,k,j] = v,F(0)
        out = StringIO()
        with patch.dict(sys.modules,{'score':SimpleNamespace(observations=observations)}), \
             patch.object(score,'recover_controls',return_value=(common,sites)),redirect_stdout(out):
            score.main()
        text = out.getvalue()
        data = validate(text,common,sites)
        inputs = {(arm,frost):(a,b) for arm,frost,a,b in observations()}
        self.assertEqual(replay(text,(common,sites),inputs),data)
        lo,hi,u,v,status = data['byte','all']
        self.assertEqual(status,'mixed')
        self.assertTrue(lo<=-power/4<=hi and u<=power/4<=v)
        self.assertEqual([r[-1] for r in data.values()].count('unresolved'),3)
        for tag in ('bound','certificate','matrix'):
            lines = text.splitlines()
            n = next(i for i,x in enumerate(lines) if x.startswith(tag+' '))
            lines[n] = lines[n].rsplit(' ',1)[0]+' 17'
            with self.assertRaises(AssertionError):
                validate('\n'.join(lines),common,sites)


if __name__=='__main__':
    unittest.main()
