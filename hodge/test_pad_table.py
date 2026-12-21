import unittest
from pad_table import ORIGINS,KEYS,tables


class Check(unittest.TestCase):
    def test_fixture(self):
        lines = []
        for x,y in ORIGINS:
            hit = x==1 and y==1
            counts = '1 3 1' if hit else '0 0 0'
            lines += [f'change {x} {y} Linear {counts}',f'change {x} {y} Chart 0 0 0']
            for mm,g in KEYS:
                after = '3 2 1 loss' if hit else '1 2 -1 win'
                lines.append(f'contrast {x} {y} {mm} {g} 1 2 -1 win {after}')
        out = list(tables(lines))
        self.assertIn('| 1 | 1 | 1 / 3 / 1 | 0 / 0 / 0 | pass | fail |',out)
        self.assertEqual(sum('| 15 | 0 | 1 |' in row for row in out),4)
        for old,new in [('1 3 1','0 0 0'),('1 3 1','1 3 0'),('1 loss','1 win'),
                        ('1 loss','2 loss'),('0 0 Chart 0','0 0 Chart 1')]:
            with self.assertRaises(AssertionError):
                list(tables([row.replace(old,new) for row in lines]))
        for corrupt in (lines[:-1],lines+lines[:1]):
            with self.assertRaises(AssertionError):
                list(tables(corrupt))


if __name__=='__main__':
    unittest.main()
