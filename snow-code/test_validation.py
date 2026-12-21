from validate_source import half,validate
from study import compare
from struct import pack
import unittest


class Validation(unittest.TestCase):
    def test_half(self):
        for n in range(31*1024):
            raw = n.to_bytes(2,'little')
            x, = half(raw)
            self.assertEqual(pack('<e',float(x)),raw)
        with self.assertRaises(AssertionError):
            half(bytes.fromhex('007c'))

    def test_decoding(self):
        for rows in [[[1]*7]*9,
                     [[1]*k+[2]*(7-k) for k in [1,3,5] for _ in range(3)],
                     [[100+i+j*8 for j in range(7)] for i in range(9)]]:
            report = compare(rows)
            validate(rows,report)
            with self.assertRaises(AssertionError):
                validate(rows,report.replace('direct 126','direct 124'))
            with self.assertRaises(AssertionError):
                validate(rows,report.replace(' pass',' fail',1))


if __name__=='__main__':
    unittest.main()
