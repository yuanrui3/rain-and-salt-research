"""Reconstruct invented uncompressed and decoded fields in a different order."""
from collections import Counter
from hashlib import sha256
import numpy as np
from integer_input import serialize, deserialize, fields
from horizon_score import filters, field


def check():
    rng = np.random.default_rng(812)
    samples = rng.normal(size=(3,2,221,3))
    samples[...,2] = abs(samples[...,2])+.1
    samples[0,0,0,0] = -0.
    samples /= np.linalg.norm(samples,axis=-1,keepdims=True)
    digest = sha256(samples.astype('<f8').tobytes()).hexdigest()
    text = serialize(samples)
    stored = deserialize(text,digest)
    for width in (0,5):
        output = fields(stored,width)
        assert len(output)==165
        for taps, pair in zip(filters(width),output,strict=True):
            for values,actual in zip(samples[1:],pair,strict=True):
                expected = field(samples[0],values,taps)
                assert Counter(zip(*actual)) == Counter(zip(*expected))
    for broken in (text.replace('-0x0.0p+0','0x0.0p+0',1),
                   text.replace('reference','area',1), text[:-1], text+'\n'):
        try:
            deserialize(broken,digest)
        except ValueError:
            continue
        raise AssertionError('corruption accepted')
    print('PASS exact round trip, signed zeros, coordinates, 330 footprints and all weights')


if __name__ == '__main__':
    check()
