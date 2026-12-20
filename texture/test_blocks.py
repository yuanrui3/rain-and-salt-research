"""Check block layout, row order, exact palettes and all selector positions."""
from fractions import Fraction as F
import numpy as np
from blocks import encode, decode, decode_scalar, encode_scalar


def read(block,i):
    a,b = block[:2]
    index = (int.from_bytes(block[2:],'little')//8**i)%8
    if index<2:
        return F(block[index],255)
    if a<=b and index>=6:
        return F(index-6)
    denominator = 7 if a>b else 5
    return F(a,255)+F((index-1)*(b-a),255*denominator)


def audit(data,h,w):
    assert len(data)==24*(h//4)*(w//4)
    out = np.empty((h,w,3))
    for y,x,k in np.ndindex(h,w,3):
        j = (y//4)*(w//4)+x//4
        offset = 16*j+8*k if k<2 else h*w+8*j
        out[y,x,k] = float(read(data[offset:offset+8],4*(y%4)+x%4))
    return out


def run():
    fixtures = []
    # Indices 0 to 7 twice, packed in increasing texel order.
    for a,b in [(0,255),(255,0),(127,127),(28,215),(234,73)]:
        fixtures.append(bytes((a,b))+bytes.fromhex('88c6fa88c6fa'))
        for i in range(16):
            for v in range(8):
                fixtures.append(bytes((a,b))+(v*8**i).to_bytes(6,'little'))
    direct = [[float(read(s,j)) for j in range(16)] for s in fixtures]
    decoded = decode_scalar(np.frombuffer(b''.join(fixtures),dtype='u1').reshape(-1,8))
    np.testing.assert_allclose(decoded,direct,atol=3e-16,rtol=0)
    np.testing.assert_allclose(decoded[129,:8],[1,0,6/7,5/7,4/7,3/7,2/7,1/7])
    rng = np.random.default_rng(217)
    for h,w in [(4,4),(8,12),(20,8)]:
        x = rng.random((h,w,3))
        x[:4,:4,0] = .5
        data = encode(x)
        np.testing.assert_allclose(decode(data,h,w),audit(data,h,w),atol=3e-16,rtol=0)
        try:
            decode(data[:-1],h,w)
        except ValueError:
            continue
        raise AssertionError('accepted truncated data')
    for value in (0,1):
        x = np.full((4,4,3),value,dtype=float)
        np.testing.assert_array_equal(decode(encode(x),4,4),x)
    for value in (-.01,1.01,np.inf,np.nan):
        try:
            encode_scalar(np.full((1,16),value))
        except ValueError:
            continue
        raise AssertionError('accepted non-unit sample')
    print('PASS 645 block fixtures, three layouts, constant channels and invalid input')


if __name__ == '__main__':
    run()
