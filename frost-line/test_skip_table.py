from skip_table import describe
import unittest


class Check(unittest.TestCase):
    def test_reference(self):
        prior = """header
demo common 4 4 3 1 0 0 7
demo first 4 4 inf inf 4 3 0
"""
        records = """header
demo common 7 5 0 0 2 1 2 2,3
demo first 7 3 2 3 0 0 0 -
"""
        data,tables = describe(records,prior)
        self.assertIn('already tied',tables[1])
        self.assertEqual(data['demo','common'][-2:],(2,'2,3'))
        for x,y in [('2,3','2,4'),('2,3','0,1'),('7 5','8 5'),('2 1 2','2 2 1'),
                    ('5 0 0','5 1 0'),('5 0 0','5 0 1'),('3 2 3','3 4 3')]:
            with self.assertRaises(AssertionError):
                describe(records.replace(x,y),prior)
        changed = records.replace('2 1 2 2,3','unreachable - - -')
        self.assertIn('unreachable',describe(changed,prior)[1][0])


if __name__=='__main__':
    unittest.main()
