"""Replay checks on invented bytes and records."""
import unittest
from itertools import product
import fold
from fold_replay import block,decode,check
from fold_archive import TIMES,candidates,check as original
from test_fold import payload


class Replay(unittest.TestCase):
    def test_all(self):
        for n in range(4):
            for z in product(range(15),repeat=n):
                self.assertEqual(block(fold.pack(z)+b'123',n),(list(z),b'123'))

    def test_streams(self):
        keys = [(str(t),'m',codec,'in','mode') for t in TIMES for codec in ('Direct','Cosine','Split')]
        data = {key:payload(key[2],('mixed','sparse','other')[i//3%3]) for i,key in enumerate(keys)}
        packets = list(candidates(data))
        rows,_ = original(data,packets)
        self.assertEqual(check(data,packets,rows),108)
        bad = rows[:]
        bad[-1] += '1'
        with self.assertRaises(AssertionError):
            check(data,packets,bad)
        sample = fold.encode(payload('Direct','mixed'),'Direct',4)
        for bad in (sample[:-1],sample+b'x'):
            with self.assertRaises(ValueError):
                decode(bad,'Direct',4)


if __name__=='__main__':
    unittest.main()
