import unittest
from slack_report import parse,report,audit
from slack_score import run


class Tables(unittest.TestCase):
    def test_extremes(self):
        endpoints = [[((0.,.5),(1.,0.))]*512]*2
        for stop in (.5,1.):
            nights = [((0.,0.),(stop if i//4%4==0 else 1.,)*2) for i in range(512)]
            lines = [' '.join(map(str,row)) for row in run(nights,endpoints)]
            data = parse(lines)
            audit(nights,endpoints,data)
            text = report(data)
            self.assertEqual('We rejected invariance.' in text,stop==.5)
            self.assertEqual(sum(s.startswith('|') for s in text.splitlines()),38)
            for i in (0,1,28,34):
                changed = lines.copy()
                p = changed[i].split()
                p[2 if i!=34 else 1] = '555'
                changed[i] = ' '.join(p)
                with self.assertRaises(AssertionError):
                    parse(changed)


if __name__=='__main__':
    unittest.main()
