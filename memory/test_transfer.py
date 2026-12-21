import unittest
from itertools import product
from fractions import Fraction as F
from random import Random
import numpy as np
from transfer import total,RULES
from transfer_score import candidates,losses


class Transfer(unittest.TestCase):
    def test_exhaustive(self):
        rng = Random(178)
        ranges = [(1,3),(5,7),(8,10)]
        for _ in range(40):
            ticks = [rng.randrange(12) for _ in range(24)]
            def cost():
                return tuple(F(rng.randrange(4),7) for k in range(3))
            low = [cost() for t in ticks]
            high = [cost() if t in (1,2,5,6,8,9) else v for t,v in zip(ticks,low)]
            paths,values = total(ticks,ranges,low,high)
            upper = paths['upper']
            brute = {}
            for p in product(*(range(a,b+1) for a,b in ranges)):
                def charge(i):
                    return high[i] if any(a<=ticks[i]<b for a,b in zip(p,upper)) else low[i]
                brute[p] = tuple(map(sum,zip(*(charge(i) for i in range(len(ticks))))))
            for name,terms in RULES.items():
                self.assertEqual(values[name],brute[paths[name]])
                if terms:
                    best = min(brute,key=lambda p:(tuple(s*brute[p][j] for j,s in terms),p))
                    self.assertEqual(paths[name],best)

    def test_fold_replay(self):
        from unittest.mock import patch
        from transfer_score import run
        from slack_score import run as previous
        from slack_report import parse
        r = np.random.default_rng(928)
        weather = np.repeat(r.normal(size=(512,19)),2,axis=0)
        nights = [((0.,0.),(.5 if i//4%4==0 else 1.,1.)) for i in range(512)]
        y = r.random((2,512,2,2))
        prior = parse([' '.join(map(str,row)) for row in previous(nights,y)])
        def read(path):
            j = int(path.name=='pairs.jsonl')
            z = np.array([h[j] for p in nights for h in p])
            return weather,z,y[j].reshape(1024,2),None
        with patch('transfer_score.audit.read',side_effect=read):
            result = list(run(nights,y,prior))
        self.assertEqual(len(result),61)
        self.assertEqual(result[-1][0],'gap')

    def test_ridge(self):
        r = np.random.default_rng(348)
        w = np.repeat(r.normal(size=(64,1,19)),2,axis=1)
        train,test = list(range(48)),list(range(48,64))
        z = r.integers(2,size=(64,2))*8
        z[test,0] = 4
        y = r.random((64,2,2))
        low,high = candidates(w,z,y,train,test,[(3,8)])
        self.assertTrue(np.any(low[::2]!=high[::2]))
        np.testing.assert_array_equal(low[1::2],high[1::2])
        ids = np.array(test)
        zeros = np.zeros_like(y[test])
        np.testing.assert_array_equal(losses(zeros,zeros,ids),0.)
        with self.assertRaises(AssertionError):
            candidates(w,z,y,train,test,[(3,9)])


if __name__=='__main__':
    unittest.main()
