"""Constructed maps only. X increases fastest inside each stored texture block."""
from itertools import product
from struct import pack
import unittest
import numpy as np
import block_pair as codec
from block_reader import fetch,site


class Blocks(unittest.TestCase):
    def test_address(self):
        # Twenty numbered blocks with a different range for each channel.
        blob = pack('<4f',-1,2,1,3)+b''.join(
            bytes([i+50*c,0])+bytes(6) for i in range(20) for c in (0,1))
        for offset in codec.ORIGINS:
            v = codec.get(blob,offset)
            for i in range(221):
                x,y = i//13+offset[0],i%13+offset[1]
                j = x//4+5*(y//4)
                for c,expected in enumerate((-1+2*j/255,2+(50+j)/255)):
                    self.assertAlmostEqual(v[i,c],expected)
                    self.assertAlmostEqual(fetch(blob,x,y,c),expected)

    def test_indices(self):
        # Index 0 through 7 twice, with both endpoint orderings.
        data = sum((i%8)<<(3*i) for i in range(16)).to_bytes(6,'little')
        block = bytes([140,0])+data+bytes([0,100])+data
        blob = pack('<4f',0,0,255,255)+block*20
        decoded = codec.get(blob,(0,0))
        for j in range(16):
            k = j%8
            for c,expected in enumerate(((140,0,120,100,80,60,40,20)[k],
                                         (0,100,20,40,60,80,0,255)[k])):
                self.assertAlmostEqual(fetch(blob,j%4,j//4,c),expected)
                self.assertAlmostEqual(decoded[13*(j%4)+j//4,c],expected)

    def test_edges(self):
        src = np.array([(i%2,j%2) for i in range(17) for j in range(13)],dtype=float)
        for offset in codec.ORIGINS:
            blob = codec.put(src,offset)
            self.assertEqual(len(blob),336)
            np.testing.assert_array_equal(codec.get(blob,offset),src)
            for x,y in product(range(20),range(16)):
                i = min(16,max(0,x-offset[0]))
                j = min(12,max(0,y-offset[1]))
                self.assertEqual((fetch(blob,x,y,0),fetch(blob,x,y,1)),(i%2,j%2))

    def test_constant(self):
        source = np.tile([.123,-.4],(221,1))
        data = codec.put(source,(1,2))
        np.testing.assert_array_equal(codec.get(data,(1,2)),source.astype('f4'))
        self.assertEqual(data[16:],bytes(320))

    def test_guards(self):
        for bad in (bytes(335),bytes(337),pack('<f',1.)+bytes(332),pack('<f',float('nan'))+bytes(332)):
            with self.assertRaises(ValueError):
                codec.get(bad,(0,0))
        for bad in (bytes(671),bytes(673),codec.put(np.tile([2.,0.],(221,1)),(0,0))*2):
            with self.assertRaises(ValueError):
                codec.decode(bad,'Chart',(0,0))
        with self.assertRaises(ValueError):
            codec.put(np.zeros((221,2)),(4,0))

    def test_angular(self):
        rng = np.random.default_rng(681)
        normal = np.concatenate((rng.normal(size=(2,221,2))*.15,np.ones((2,221,1))),axis=2)
        normal /= np.linalg.norm(normal,axis=2,keepdims=True)
        for mode,origin in product(codec.MODES,codec.ORIGINS):
            data = codec.encode(normal,mode,origin)
            self.assertEqual(len(data),672)
            uv,actual = codec.decode(data,mode,origin)
            check = [site(data,mode,origin,i) for i in range(221)]
            np.testing.assert_allclose(actual,np.transpose(check,(1,0,2)),rtol=0,atol=1e-12)
            self.assertLess(np.max(abs(normal-actual)),.25)


if __name__=='__main__':
    unittest.main()
