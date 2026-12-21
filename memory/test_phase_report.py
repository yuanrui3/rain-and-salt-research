import unittest
from phase_report import read,report,HERE


class Published(unittest.TestCase):
    def test_replay(self):
        rows = read()
        self.assertEqual(report(rows),(HERE/'PhaseResults.md').read_text())
        self.assertEqual(rows['middle',24],(0,2,0,1,1,1))


if __name__=='__main__':
    unittest.main()
