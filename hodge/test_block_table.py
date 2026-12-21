"""Constructed reversal, missing layout and duplicate detection."""
from block_table import parse,summarize,ORIGINS,GROUPS,MODES,COMPARISONS
import unittest


def fixture():
    yield 'source 8 analytic 0 0 0 0'
    for x,y in ORIGINS:
        for mode in MODES:
            stem = f'8 analytic {mode} {x} {y}'
            yield f'normal {stem} 0.1 0.1 0 0 0 0'
            for w,g in GROUPS:
                v = '0.1' if mode=='Chart' else '0.05'
                if (x,y,w,g)==(0,1,'5','plane') and mode!='Chart':
                    v = '0.15'
                yield f'light {stem} {w} {g} 0.2 0.1 {v}'
        sign = 'fail win win loss win' if (x,y)==(0,1) else 'pass win win win win'
        yield f'decision 8 analytic Linear Chart {x} {y} {sign}'
        yield f'decision 8 analytic Arc Linear {x} {y} fail tie tie tie tie'


class Tables(unittest.TestCase):
    def test_reversal(self):
        case = '8','analytic'
        lines = list(fixture())
        data = parse(lines,[case])
        passes,ranges = summarize(data,case,COMPARISONS[0])
        self.assertEqual(len(passes),15)
        self.assertNotIn((0,1),passes)
        self.assertEqual(ranges[2][-2:],(1,0))
        self.assertEqual(summarize(data,case,COMPARISONS[1])[1][0][-2:],(0,16))
        for bad in (lines[:-1],lines+lines[:1],[r.replace('loss','win') for r in lines],
                    [r.replace('0.15','0.25') for r in lines]):
            with self.assertRaises(AssertionError):
                parse(bad,[case])


if __name__=='__main__':
    unittest.main()
