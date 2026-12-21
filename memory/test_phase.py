"""Small rounding fixtures, independent of weather data."""
from fractions import Fraction as F
import unittest
from phase import measure,replay
from phase_score import oracle


class Phase(unittest.TestCase):
    def test_isolated(self):
        z = [(F(0),F(1,4),F(1,4)),(F(1,4),F(5,8),F(5,8))]
        self.assertEqual(measure(z,2,oracle(z,2)),(True,0,True,False))

    def test_halfway(self):
        z = [(F(0),F(1,2),F(1))]
        self.assertEqual(measure(z,0,oracle(z,0)),(True,1,True,False))
        self.assertEqual(measure(z,1,oracle(z,1)),(True,1,True,True))
        nights = [((F(3,8),F(1,8)),(F(1),F(1)))]
        self.assertEqual(replay(nights,z,2),(1,1,1))

    def test_driver(self):
        from phase_score import run
        # Two histories change labels, both orders stay distinct.
        sample = [((0,F(1,2)),(1,1)),((F(1,2),0),(1,1))]
        rows = list(run(sample,[1,2]))
        self.assertEqual(len(rows),26)
        for mode,b,zero,shifted,changed,merged,length,exists,always in rows:
            self.assertEqual((zero,shifted,changed,merged,exists),(1,0,2,0,1))
            self.assertEqual((length,always),(1,1) if mode=='middle' else (F(1,2),0))

    def test_exhaustive(self):
        # All events lie on eighths. Odd sixteenths cover open cells.
        levels = [F(i,8) for i in range(9)]
        for b in (0,1,2):
            d = 1<<b
            for i,l in enumerate(levels):
                for h in levels[i+1:]:
                    for t in levels[i+1:levels.index(h)+1]:
                        rows = [(l,t,h)]
                        mask = []
                        for j in range(16):
                            p = F(j,16)
                            def nearest(v):
                                grid = [(F(k)+p)/d for k in range(-1,d+1)]
                                return min(reversed(grid),key=lambda q:abs(q-v))
                            mask.append(nearest(l)<t<=nearest(h))
                        self.assertEqual(measure(rows,b,oracle(rows,b)),
                                         (mask[0],F(sum(mask[1::2]),8),any(mask),all(mask)))


if __name__=='__main__':
    unittest.main()
