import unittest
from fractions import Fraction as Q
from payload import direct,encode,rounded


class Payload(unittest.TestCase):
    def test_grid(self):
        q = [Q(j,8) for j in (0,1,2,3,4,7,8)]
        params = [(i,2) for i in range(1,10)]
        rows = [[b+g*x for x in q] for b,g in params]
        for size,(data,err) in [(126,direct(rows)),(46,encode(rows,q,params))]:
            self.assertEqual((len(data),err),(size,0))
        self.assertEqual(encode(rows,q,params)[0][:2],bytes.fromhex('0030'))
        self.assertEqual(sum(len(encode(rows[i:i+3],q,params[i:i+3])[0])
                             for i in range(0,9,3)),66)

    def test_round(self):
        data,v = rounded([Q(1,3),Q(1,2**27),Q(2049,2048)])
        self.assertEqual(v,[Q(1365,4096),0,1])
        self.assertEqual(data[-2:],bytes.fromhex('003c'))
        self.assertEqual(direct([[Q(1,3)]])[1],Q(1,4096))
        self.assertEqual(encode([[1,Q(4,3),2]],[0,Q(1,3),1],[(1,1)])[1],Q(1,16384))
        with self.assertRaises(OverflowError):
            rounded([70000])


if __name__=='__main__':
    unittest.main()
