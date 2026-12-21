from changes_table import table,replay
from changes_score import run,metrics
from random import Random
import unittest


class Tables(unittest.TestCase):
    def test_complete(self):
        # Each adjacent pair of levels requires its own cut.
        z = [((i/32,)*2,((i+1)/32,)*2) for i in range(28)]
        z += [((i/32,(i+1)/32),(28/32,28/32)) for i in range(26)]
        z += [z[0]]*(512-len(z))
        lines = list(run(z))
        cases,md = table(z,lines)
        self.assertEqual(cases['31'],(28,26,26,26,1))
        self.assertEqual(cases['free'],cases['earlier'])
        self.assertEqual(len(md.splitlines()),9)
        for old,new in [('28 26','28 25'),('1,2,3','1,2,2'),('27 infeasible','27 feasible')]:
            with self.assertRaises(AssertionError):
                table(z,[x.replace(old,new) for x in lines])

    def test_sweep(self):
        rng = Random(32)
        for _ in range(100):
            vals = list(range(2+rng.randrange(12)))
            nights = [tuple(zip(rng.sample(vals,2),rng.sample(vals,2))) for _ in range(50)]
            values = sorted(set(x for pair in nights for h in pair for x in h))
            path = list(range(1,len(values)))
            self.assertEqual(replay(nights,path),metrics(nights,values,tuple(path)))


if __name__=='__main__':
    unittest.main()
