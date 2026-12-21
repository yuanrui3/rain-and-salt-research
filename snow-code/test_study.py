import unittest
from study import compare


class Study(unittest.TestCase):
    def test_separate(self):
        rows = [[1]*k+[2]*(7-k) for k in [1,3,5] for _ in range(3)]
        lines = compare(rows).splitlines()
        self.assertEqual(lines[0],'direct 126 0')
        for pct,i in zip([1,2,5],[1,6,11]):
            for j in range(3):
                self.assertTrue(lines[i+j].startswith(f'{pct} S{j+1} feasible tight 22 '))
                self.assertTrue(lines[i+j].endswith('pass'))
            self.assertEqual(lines[i+3],f'{pct} pool excluded')
            self.assertEqual(lines[i+4],f'{pct} controls 0 9 pass')

    def test_constant(self):
        lines = compare([[1]*7]*9).splitlines()
        self.assertEqual(lines[4],'1 pool feasible tight 46 0 pass')
        self.assertEqual(lines[5],'1 controls 9 9 pass')


if __name__=='__main__':
    unittest.main()
