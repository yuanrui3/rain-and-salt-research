"""Replay five modes from files with an independent Split reader."""
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from pair_reader import columns, pair
from normal_pair import MODES, encode, decode
from test_normal_pair import reject


def replay(source):
    results = []
    with TemporaryDirectory() as tmp:
        for mode in MODES:
            raw = encode(source, mode, 'Split', False)
            path = Path(tmp)/mode
            path.write_bytes(raw)
            assert path.stat().st_size == 476
            with path.open('rb') as stream:
                actual = pair(stream, mode)
            np.testing.assert_allclose(actual, decode(raw, mode, 'Split', False),
                                       rtol=0, atol=1e-12)
            results.append(actual)
            reject(pair, BytesIO(raw[:-1]), mode)
            reject(pair, BytesIO(raw+b'x'), mode)
            for offset in (4, 224, 237, 242, 462, 475):
                changed = bytearray(raw)
                changed[offset] = 0xff
                reject(pair, BytesIO(changed), mode)
    return results


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    q = columns()
    np.testing.assert_allclose(q.T@q, np.eye(412), atol=1e-13, rtol=0)
    r = np.random.default_rng(83).normal(size=(2, 221, 3))
    r[:, :, 2] = np.abs(r[:, :, 2])+.3
    r /= np.linalg.norm(r, axis=2, keepdims=True)
    replay(r)
    replay(np.broadcast_to([0., 0., 1.], r.shape))
    print('PASS independent Split basis, 10 files and 80 invalid streams')
