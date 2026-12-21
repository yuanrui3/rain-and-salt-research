"""Test formatting and an invented full four-condition archive."""
from fractions import Fraction as F
from unittest import TestCase,main

from assign_check import unpack
from assign_report import build,format_gap,format_mask
from assign_score import classify


def example():
    lines = []
    for frost in ['byte','continuous']:
        for group,n in [('all',164),('omit30',163)]:
            scale = 2**161*16*n
            paths = [[(0,scale*(j-8)) for j in range(16)]]*2
            lines.append(f'case {frost} {group} {scale}')
            for p,path in enumerate(paths):
                for j,(x,y) in enumerate(path):
                    lines.append(f'site {p} {j} {x} {y}')
            for row in classify(paths,scale):
                lines.append('range '+' '.join(str(x) if x is not None else '-' for x in row))
    return '\n'.join(lines)


class Reporting(TestCase):
    def test_outward(self):
        for sign in [-1,1]:
            for u in [F(0),F(1,7),F(1,10**19),F(123,10**15)]:
                x = u*sign
                lo,hi = [F(format_gap(x,t).replace('−','-'))/10**12 for t in (True,False)]
                self.assertTrue(lo<=x<=hi and hi-lo<=F(1,10**18))
        self.assertEqual(format_mask(0),'`0000`')
        self.assertEqual(format_mask(65535),'`ffff`')
        self.assertEqual(format_mask(None),'—')

    def test_complete(self):
        archive = example()
        data = unpack(archive)
        text = build(data)
        self.assertEqual(text.count('### '),4)
        self.assertEqual(text.count('| 8 | 12,870 |'),4)
        self.assertEqual(text.count('| 0 | 1 |'),4)
        for rows in data.values():
            self.assertEqual(rows[0][-1],'unresolved')
            self.assertEqual(rows[8][-1],'mixed')
            self.assertEqual(rows[16][-1],'negative')
        with self.assertRaises(AssertionError):
            unpack(archive.replace('range 1 16','range 1 17',1))


if __name__=='__main__':
    main()
