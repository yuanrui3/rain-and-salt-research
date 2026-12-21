import unittest
from table import tables,HERE
from study import compare


class Table(unittest.TestCase):
    def test_fixtures(self):
        # Six variable and three nearly constant rows, matching control counts.
        rows = [[100]*3+[120 if i<6 else 108]*4 for i in range(9)]
        report = compare(rows)
        bounds = (HERE.parent/'snow-angle'/'bounds.txt').read_text()
        blocks = tables(report,bounds)
        self.assertIn('| 1% | yes | yes | yes | yes | 0/9 | 9/9 | pass |',blocks[0])
        self.assertIn('| 5% | pool |',blocks[1])
        for original,replacement in [('22 ','23 '),('46 ','45 '),(' 9 pass',' 8 pass'),
                                      (' pass',' fail'),('1 S2','1 S1')]:
            wrong = report.replace(original,replacement,1)
            self.assertNotEqual(wrong,report)
            with self.assertRaises(AssertionError):
                tables(wrong,bounds)


if __name__=='__main__':
    unittest.main()
