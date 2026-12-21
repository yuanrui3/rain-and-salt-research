"""A constructed shared payload with different preferred decoders."""
from math import sin, cos, acos, hypot, sqrt
import numpy as np
from normal_pair import encode, decode, metrics

# Exact binary32 value of the shared peak nearest 1.4.
STEP = (11744051/8388608)/7


def target(r, t):
    return np.array([[sin(r)*cos(t), sign*sin(t), cos(r)*cos(t)] for sign in (-1, 1)])


def linear(r, t):
    h = hypot(r, t)
    return np.array([[r*sin(h)/h, sign*t*sin(h)/h, cos(h)] for sign in (-1, 1)])


def source(r, t):
    image = np.tile([0., 0., 1.], (2, 221, 1))
    image[:, 14] = target(1.4, 0)
    image[:, 28] = target(0, 1.4)
    image[:, 84] = target(r, t)
    return image


def verify():
    print('r t Arc_E Arc_D Linear_E Linear_D (x1000)')
    for incoming in (False, True):
        streams = set()
        for r, t, signs in [(.67, .79, 'WW'), (.67, .74, 'LL'), (.64, .74, 'WL')]:
            data = source(r, t)
            h = acos(cos(r)*cos(t))
            for a, b in ((r, t), (h*sin(r)*cos(t)/sin(h), h*sin(t)/sin(h))):
                assert 2.5 < a/STEP < 3.5 and 3.5 < b/STEP < 4.5
            record = []
            for mode, formula in [('Arc', target), ('Linear', linear)]:
                raw = encode(data, mode, 'Direct', incoming)
                streams.add(raw)
                restored = decode(raw, mode, 'Direct', incoming)
                analytic = source(0., 0.)
                for site, i, j in [(14,7,0), (28,0,7), (84,3,4)]:
                    analytic[:, site] = formula(i*STEP, j*STEP)
                np.testing.assert_allclose(restored, analytic, atol=1e-15, rtol=0)
                e, d, _, bad = metrics(data, restored)
                assert not bad
                a, b = analytic-data
                assert abs(e-hypot(*a.flat,*b.flat)/sqrt(442)) < 1e-15
                assert abs(d-hypot(*(b-a).flat)/sqrt(221)) < 1e-15
                record.extend((e,d))
            assert ''.join('W' if x < y else 'L' for x,y in zip(record[:2],record[2:])) == signs
            if not incoming:
                print(r, t, *(f'{v*1000:.6f}' for v in record))
        assert len(streams) == 1 and len(streams.pop()) == 476


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
