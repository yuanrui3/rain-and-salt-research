from trend_table import describe
import unittest


class Table(unittest.TestCase):
    def test_choices(self):
        report = """header
CR_16.txt common 20 31 inf 3/4 0 0 50
CR_16.txt first 20 31 inf inf 7 43 0
"""
        def blocks(s):
            return describe(s,['CR_16.txt'])[1]
        p,q = blocks(report)
        self.assertIn('∞ | 0.75 | 0 / 0 / 50 | yes | yes',p)
        self.assertIn('∞ | ∞ | 7 / 43 / 0 | no | no',q)
        for key,wrong in [('20 31','19 30'),('0 0 50','0 1 50'),('7 43 0','7 42 1'),
                          ('inf 3/4','1/4 3/4'),('common','first')]:
            with self.assertRaises(AssertionError):
                blocks(report.replace(key,wrong,1))


if __name__=='__main__':
    unittest.main()
