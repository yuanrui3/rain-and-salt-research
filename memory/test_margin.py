"""Exhaustive direct-label controls on invented arrivals only."""
from itertools import product,combinations
from fractions import Fraction as F
from random import Random
import unittest

from margin import index,precision,holds,optimum,unrestricted
from margin_check import verify,minimum_cuts


def brute(nights,cap,limit):
    levels,_ = index(nights)
    best = None
    for k in range(1,min(cap+1,len(levels))):
        for ranks in combinations(range(1,len(levels)),k):
            cuts = [(levels[j]+levels[j-1])/2 for j in ranks]
            def encode(h):
                return [sum(c<=x for c in cuts) for x in h]
            changing = 0
            for a,b in nights:
                p,q = encode(a),encode(b)
                if p[0]==q[0] or p[1]==q[1]:
                    break
                changing += int(p[0]!=p[1])+int(q[0]!=q[1])
            else:
                if changing<=limit:
                    margin = min(abs(x-c) for x in levels for c in cuts)
                    key = (-margin,changing,k,ranks[::-1])
                    best = key if best is None else min(best,key)
    if best is not None:
        return -2*best[0],(best[1],best[-1][::-1])


class Margins(unittest.TestCase):
    def compare(self,nights,cap,limit):
        result = optimum(nights,cap,limit)
        self.assertEqual(result[:2] if result else None,brute(nights,cap,limit))
        if result:
            verify(nights,cap,limit,result)
            levels,_ = index(nights)
            g,(cost,ranks),_ = result
            self.assertTrue(holds(levels,ranks,g/3))
            self.assertFalse(holds(levels,ranks,g/2))
        else:
            n = minimum_cuts(nights,F(0),True)
            if limit==2*len(nights):
                self.assertTrue(n is None or n>cap)

    def test_clipped(self):
        z = [((0,0),(1,1))]
        self.assertEqual(optimum(z,1,0),(1,(0,(1,)),None))
        self.assertTrue(holds([F(0),F(1)],[1],F(499,1000)))
        self.assertFalse(holds([F(0),F(1)],[1],F(1,2)))
        self.assertEqual(precision(F(1,2**16)),17)
        self.assertEqual(precision(F(1,2**16)+F(1,2**60)),16)

    def test_grid(self):
        for z in product([0.,.25,1.],repeat=4):
            sample = [(z[:2],z[2:])]
            self.compare(sample,2,2)
            self.compare(sample,1,0)
            self.assertEqual(unrestricted(sample),(brute(sample,3,2) or [0])[0])

    def test_multicut(self):
        rng = Random(365)
        vals = [0.,.125,.25,.5,.75,.875,1.]
        for j in range(40):
            cases = [tuple(zip(rng.sample(vals,2),rng.sample(vals,2))) for _ in range(3)]
            self.compare(cases,3,2)
            self.compare(cases,6,6)
            self.assertEqual(unrestricted(cases),brute(cases,6,6)[0])

    def test_coincident(self):
        z = [((0,.5),(.5,1)),((.25,0),(1,.5))]
        self.compare(z,3,4)
        self.compare(z,2,2)
        self.assertEqual(unrestricted([((0,1),(0,0))]),0)

    def test_full_log(self):
        from margin_score import run
        rows = [((j/32,)*2,((j+1)/32,)*2) for j in range(30)]
        rows += [((0.,.03125),(1.,1.)),((0.,.0625),(1.,1.))]
        rows += [rows[0]]*(512-len(rows))
        # Use 30/32 as the final level, avoiding an unused extra cell.
        rows = [tuple(tuple(min(x,30/32) for x in h) for h in pair) for pair in rows]
        cuts = ','.join(map(str,range(1,31)))
        output = list(run(rows,['31 30 2 2 3 2 '+cuts]))
        self.assertEqual(output,['fixed 0','recentered 1/64 6',
            'primary 1/64 6 1 2 30 infeasible '+cuts,
            'any_changes 1/64 6 1 2 30 infeasible '+cuts,'unlimited 1/64 6'])


if __name__=='__main__':
    unittest.main()
