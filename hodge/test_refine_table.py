import unittest
from refine_table import ORIGINS,MATERIALS,parse,summary,verdict


class Tally(unittest.TestCase):
    def test_tradeoff(self):
        lines = []
        for m in MATERIALS:
            for x,y in ORIGINS:
                label = f'{m} {x} {y}'
                lines.extend([f'score {label} Original 0 1 1 1 1 1 1 1',
                              f'score {label} Site 0 1 1 1 1 1 1 1',
                              f'score {label} Area 6 1 1 .9 2 1 .8 .9'])
                for control in ('Original','Site'):
                    lines.append(f'compare {label} {control} loss tie win win')
        values,rows = parse(lines)
        self.assertTrue(verdict(rows))
        for m,c,g,*totals in summary(rows):
            self.assertEqual(totals,[0,0,16,16,0,0,16] if g=='plane' else [0,16,0,16,0,0,0])
        for old,new in [('Area 6','Area 0'),('loss tie','loss win'),('1 .9 2','1 1.1 2'),
                        ('Site 0','Site 443'),('1 .9 2','1 nan 2')]:
            with self.assertRaises(AssertionError):
                parse([s.replace(old,new) for s in lines])
        rows['analytic',(0,0),'Site'] = ('loss','tie','win','tie')
        self.assertFalse(verdict(rows))


if __name__=='__main__':
    unittest.main()
