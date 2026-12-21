"""Verify indexing, reconstruction, compressor failures and the full invented pipeline."""
from itertools import product
import unittest
import numpy as np
import fold_archive as a
import pair_score
from test_fold import payload


class Archive(unittest.TestCase):
    def test_offsets(self):
        rows = [b'123',bytes(476),b'x']
        data = a.indexed(rows)
        self.assertEqual([a.record(data,3,j) for j in range(3)],rows)
        self.assertEqual(data[:12],bytes([12,0,0,0,15,0,0,0,235,1,0,0]))
        for bad in (data[:11],data[:-1],bytes(12)+data[12:],data+b'x'*476):
            with self.assertRaises(ValueError):
                a.record(bad,3,2)
        for bad in ([],[b''],[bytes(477)]):
            with self.assertRaises(ValueError):
                a.indexed(bad)

    def test_corrupt(self):
        data = {(str(t),'example','Split','out','Linear'):payload('Split','mixed')
                for t in a.TIMES}
        archive = list(a.candidates(data))
        lines,k = a.check(data,archive)
        self.assertEqual((len(lines),k),(10,0))
        with self.assertRaises(AssertionError):
            a.check(data,archive+[archive[-1]])
        with self.assertRaises(ValueError):
            a.check(data,archive[:-1]+[archive[-1][:-2]])
        with self.assertRaises(AssertionError):
            a.check(data,[archive[0],*archive[:0:-1]])

    def test_complete(self):
        rng = np.random.default_rng(312)
        example = []
        for t,m in product(a.TIMES,a.MATERIALS):
            z = np.zeros((2,221,3))
            z[:,:,2] = 1.
            z[:,:t,:2] = rng.normal(scale=.1,size=(2,t,2))
            z /= np.linalg.norm(z,axis=2,keepdims=True)
            example.append((t,m,z))
        scores = list(pair_score.rows(example))
        raw = a.inputs(example,scores)
        lines,k = a.check(raw,a.candidates(raw))
        self.assertEqual((len(lines),k),(811,0))
        self.assertEqual(len({tuple(r.split()[:5]) for r in lines[1:]}),810)


if __name__=='__main__':
    unittest.main()
