from fractions import Fraction as F
import unittest
from phase_score import run
from phase_report import audit,report


class Summary(unittest.TestCase):
    def test_integer_rounding(self):
        for x in (F(1,2),F(1,2**17),F(1,2**22)):
            nights = [((0,x),(1,1)),((x,0),(1,1))]
            lines = [' '.join(map(str,row)) for row in run(nights,[1,2])]
            rows = audit(nights,[1,2],lines)
            text = report(rows)
            self.assertEqual(text.count('| 16 |'),2)
            self.assertEqual('test passed' in text,x>=F(1,2**17))
            for index in (2,3,4,5,6,7,8):
                data = lines[0].split()
                data[index] = '8'
                with self.assertRaises(AssertionError):
                    audit(nights,[1,2],[' '.join(data),*lines[1:]])


if __name__=='__main__':
    unittest.main()
