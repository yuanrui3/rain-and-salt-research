"""Check every displayed precision level and both saved witnesses."""
import unittest
from stable_score import load
from margin_table import HERE,verify,format_table


class Report(unittest.TestCase):
    def test_archive(self):
        nights = load(HERE.parent,512)[0]
        lines = (HERE/'margin.txt').read_text().splitlines()
        prior = (HERE/'changes.txt').read_text().splitlines()
        verify(nights,prior,lines)
        report = (HERE/'MarginResults.md').read_text()
        self.assertEqual([s for s in report.splitlines() if s.startswith('|')],
                         format_table(lines).splitlines())
        for line in lines[2:4]:
            label,_,_,ok,cost,num,boundary,_ = line.split()
            expected = f'{label} {"pass" if int(ok) else "fail"} {cost} {num} {boundary}'
            self.assertIn(expected,report.splitlines())


if __name__=='__main__':
    unittest.main()
