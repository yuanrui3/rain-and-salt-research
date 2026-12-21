"""Graph replay on short generated logs only."""
from fractions import Fraction as F
from itertools import product
from random import Random
import unittest

from stable_verify import classify,verify
from stable_score import score
from stable import solve


class Graph(unittest.TestCase):
    def test_all(self):
        for z in product([0.,.5,1.],repeat=8):
            nights = [(z[:2],z[2:4]),(z[4:6],z[6:])]
            spans = [sorted(h) for pair in nights for h in pair]
            sizes,x,y,_ = solve(nights)
            self.assertEqual(classify(spans),(len(sizes),max(sizes),x,y))

    def test_controls(self):
        rng = Random(941)
        for n in (6,39,71):
            inputs = [tuple(rng.sample(range(257),2)) for _ in range(n*2)]
            arrivals = [tuple(row[j]/256 for row in inputs[i:i+2]) for i in range(0,2*n,2)
                        for j in (0,1)]
            endpoints = [[(rng.random(),rng.random()) for _ in arrivals] for _ in range(2)]
            effects = [[F(y)-F(x) for x,y in col] for col in endpoints]
            lines = list(score(list(zip(arrivals[::2],arrivals[1::2])),
                               [list(zip(r[::2],r[1::2])) for r in endpoints]))
            text = '\n'.join(' '.join(map(str,r)) for r in lines)
            verify(arrivals,effects,text)
            for prefix in ('control union','components','floor 10','control uniform5','nights'):
                with self.assertRaises(AssertionError):
                    verify(arrivals,effects,text.replace(prefix,prefix+' 0'))


if __name__=='__main__':
    unittest.main()
