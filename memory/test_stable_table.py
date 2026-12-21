"""Invented totals to exercise table checks."""
from stable_table import parse
import unittest

REPORT = """components 40 60 1024
nights 512 11 22 33 479
stable 32 33 6 0
within 2 27
within 10 27
union 28
control constant 0 0 512 512
control uniform5 23 17 150 155
control uniform8 30 20 121 121
control union 55 41 0 0
control stable 0 0 33 33
floor 2 0.01 0.02 0.03
floor 10 0.01 0.02 0.03
"""
CHANNELS = """step group roughness normal
2 direct 0.005 0.004
2 chain 0.010 0.006
2 forced 0.015 0.010
10 direct 0.005 0.004
10 chain 0.010 0.006
10 forced 0.015 0.010
"""


class Tables(unittest.TestCase):
    def test_table(self):
        totals,a,b = parse(REPORT,CHANNELS)
        self.assertEqual(totals[-3:],(33,6,0))
        self.assertEqual(len(a.splitlines()),7)
        self.assertEqual(len(b.splitlines()),8)
        for src,dst in [('1024','1023'),('22 33','20 33'),('6 0','6 1'),('32 33','32 32'),
                        ('23 17','23 10'),('30 20','10 9'),('0.03','0.04'),('33 33','33 34')]:
            with self.assertRaises(AssertionError):
                parse(REPORT.replace(src,dst),CHANNELS)
        for src,dst in [('2 direct','2 chain'),('0.005','0.006'),('0.015','NaN')]:
            with self.assertRaises(AssertionError):
                parse(REPORT,CHANNELS.replace(src,dst))


if __name__=='__main__':
    unittest.main()
