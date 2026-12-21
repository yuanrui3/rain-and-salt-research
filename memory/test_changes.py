"""Compare both algorithms to every subset of the candidate cut ranks."""
from itertools import combinations,product
from random import Random
import unittest
from changes import partition
from changes_score import checked,metrics


def brute(nights):
    values = sorted(set(x for night in nights for row in night for x in row))
    best = {}
    for n in range(len(values)):
        for path in combinations(range(1,len(values)),n):
            def label(x):
                return sum(x>=values[i] for i in path)
            if any(label(a[j])==label(b[j]) for a,b in nights for j in (0,1)):
                continue
            cost = sum(label(x)!=label(y) for pair in nights for x,y in pair)
            key = (cost,n,path[::-1])
            if n not in best or key<best[n]:
                best[n] = key
    def decide(k):
        row = min((entry for n,entry in best.items() if k is None or n<=k),default=None)
        return (row[0],row[2][::-1]) if row is not None else None
    return decide


class Changes(unittest.TestCase):
    def compare(self,nights):
        expected = brute(nights)
        budgets = (None,0,1,2,3,4,8)
        seen = []
        for k,data,path in checked(nights,budgets):
            self.assertEqual(None if data is None else (data[1],path),expected(k))
            seen.append(k)
        self.assertEqual(tuple(seen),budgets)

    def test_grid(self):
        for x in product([0.,.5,1.],repeat=8):
            self.compare([(x[:2],x[2:4]),(x[4:6],x[6:])])

    def test_larger(self):
        rng = Random(866)
        for n in range(1,10):
            for _ in range(10):
                rows = [[rng.sample([j/8 for j in range(9)],2) for _ in range(2)] for i in range(n)]
                self.compare([tuple(zip(*r,strict=True)) for r in rows])

    def test_multiple(self):
        r = [((0.,1.),(.5,.5)),((.25,.25),(.5,.5)),((.5,.5),(.75,.75))]
        self.compare(r)
        self.assertEqual(metrics(r,[0.,.25,.5,.75,1.],(1,2,3,4)),(4,1,1,4,4))
        self.assertEqual(partition(r,[None]),{None:(1,(2,3))})

    def test_example(self):
        from bisect import bisect_right
        from pathlib import Path
        z = [((0,.25),(.25,1)),((.5,.75),(1,.25))]
        self.compare(z)
        self.assertEqual(partition(z,[2,3,None]),
                         {2:(4,(1,3)),3:(3,(1,2,4)),None:(3,(1,2,4))})
        levels = [0,.25,.5,.75,1]
        self.assertEqual(metrics(z,levels,(1,3)),(2,4,2,4,1))
        self.assertEqual(metrics(z,levels,(1,2,4)),(3,3,2,5,2))
        text = Path(__file__).with_name('ChangesExample.md').read_text()
        for name,pair in zip('AB',z,strict=True):
            for tag,(x,y) in zip(('Rain first','Cold first'),pair,strict=True):
                row = f'| {name} | {tag} | {int(x*4)} | {int(y*4)} |'
                for path in [(1,3),(1,2,4)]:
                    row += f' {bisect_right(path,x*4)} → {bisect_right(path,y*4)} |'
                self.assertIn(row,text)

    def test_single_level(self):
        self.assertEqual(partition([((0,0),(0,0))],[None]),{None:None})
        self.assertEqual(partition([((0,0),(1,1))],[None]),{None:(0,(1,))})
        self.assertEqual(partition([((0,0),(1,1))],[0]),{0:None})
        with self.assertRaises(ValueError):
            partition([((0,0),(1,1))],[-1])


if __name__=='__main__':
    unittest.main()
