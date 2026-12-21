"""Only constructed inputs. No film replay."""
from io import BytesIO
from itertools import product
from struct import pack as binary
import unittest
import numpy as np
import normal_pair
import fold
import fold_check


def block(digits):
    n = len(digits)
    word = sum((v+7)*16**i for i,v in enumerate(digits))
    return binary('<f',1.)+word.to_bytes((n+1)//2,'little')


def payload(codec,kind):
    def series(n,j):
        for i in range(n):
            if kind=='mixed':
                yield 1 if j==0 or i%2 else -1
            elif kind=='sparse':
                yield int(i==j)
            else:
                yield 1+j
    return b''.join(block(list(series(n,j))) for j in range(2) for n in fold.lengths(codec))


class Coding(unittest.TestCase):
    def roundtrip(self,original,codec):
        records = []
        for modes in (1,3,4):
            data = fold.encode(original,codec,modes)
            self.assertEqual(fold.decode(data,codec,modes),original)
            fold_check.verify(original,codec,modes,data)
            records.append(data)
        return records

    def test_modular(self):
        for a,b,m in product(range(15),range(15),range(4)):
            x,y = fold.transform(a,b,m)
            self.assertEqual(fold.transform(x,y,m,True),(a,b))

    def test_rank(self):
        for n in range(4):
            seen = set()
            for z in product(range(15),repeat=n):
                data = fold.pack(z)
                self.assertNotIn(data,seen)
                seen.add(data)
                stream = BytesIO(data)
                self.assertEqual(fold.read(stream,n),list(z))
                self.assertEqual(stream.read(),b'')
        for n in (13,17,192,204,208,220):
            for k in range(n+1):
                self.assertEqual(1+fold.width(n,k),fold_check.cost(n,k))

    def test_mode_costs(self):
        for codec in normal_pair.CODECS:
            i,t,f = self.roundtrip(payload(codec,'mixed'),codec)
            self.assertLess(len(f),min(len(t),len(i)))
            self.assertEqual(f[0],255)
            i,t,f = self.roundtrip(payload(codec,'sparse'),codec)
            self.assertEqual((len(t),len(f)),(len(i)+1,len(i)+1))
            self.assertEqual(f[0],0)

    def test_normals(self):
        rng = np.random.default_rng(1976)
        for n in (0,25,221):
            normals = np.zeros((2,221,3))
            normals[:,:,2] = 1
            normals[:,:n,:2] = rng.normal(size=(2,n,2))*.1
            normals /= np.linalg.norm(normals,axis=2,keepdims=True)
            for mode,codec,assignment in product(normal_pair.MODES,normal_pair.CODECS,[False,True]):
                src = normal_pair.encode(normals,mode,codec,assignment)
                self.roundtrip(src,codec)

    def test_malformed(self):
        for bad in (b'',bytes([3]),bytes([1,28]),bytes([2]),bytes([2,255])):
            with self.assertRaises(ValueError):
                fold.read(BytesIO(bad),2)
        src = payload('Direct','sparse')
        record = fold.encode(src,'Direct',4)
        for data in [record+b'X',record[:-1],bytes([3])+record[1:]]:
            with self.assertRaises(ValueError):
                fold.decode(data,'Direct',3)
        for index,mask in [(224,240),(237,240),(4,15)]:
            bad = bytearray(src)
            bad[index] |= mask
            with self.assertRaises(ValueError):
                fold.encode(bytes(bad),'Direct',4)
        for peak in (0.,-1.,float('inf'),float('nan')):
            with self.assertRaises(ValueError):
                fold.encode(binary('<f',peak)+src[4:],'Direct',1)
        # A fixed-width record is a raw record with its own validation.
        self.assertEqual(fold.decode(src,'Direct',4),src)
        with self.assertRaises(ValueError):
            fold.decode(src+b'X','Direct',4)


if __name__=='__main__':
    unittest.main()
