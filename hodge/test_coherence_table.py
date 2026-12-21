import unittest
from itertools import product
from coherence_table import parse,summary,verdict,MATERIALS,ORIGINS,GROUPS


class Decisions(unittest.TestCase):
    def test_recovery(self):
        lines = []
        for m,(x,y),g in product(MATERIALS,ORIGINS,GROUPS):
            parts = [
                '-1 -2 1 2 -1 1 3 2 win win win loss win loss',
                '1 1 -2 0 -1 -1 2 0 loss loss win win loss win',
                '1 1 0 0 1 1 0 0 loss loss loss loss loss loss',
                '0 1 0 0 1 1 0 0 tie loss loss loss tie loss']
            lines.append(f'{m} {x} {y} {g} {parts[x]}')
        rows = parse(lines)
        self.assertEqual(verdict(rows),(True,True))
        for row in summary(rows):
            self.assertEqual(row[2:],(4,4,8,4,4,4,0))
        for old,new in [('3 2 win','3 0 win'),('1 3 2 win','1 3 2 loss'),
                        ('-2 1 2','-2 0 2'),('1 3 2 win','nan 3 2 win')]:
            with self.assertRaises(AssertionError):
                parse([s.replace(old,new) for s in lines])


if __name__=='__main__':
    unittest.main()
