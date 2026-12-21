"""Synthetic checks only. No trajectory or contact source is imported."""
import numpy as np
from visit_stream import encode, decode, MODES, K
from test_normal_pair import reject
from visit_audit import replay


def toy(seed):
    xy = np.random.default_rng(seed).normal(size=(221,2))*.05
    n = np.column_stack((xy,np.ones(221)))
    return n/np.linalg.norm(n,axis=1,keepdims=True)


def run():
    pole = np.tile(K,(221,1))
    x,y,z,w = [toy(i) for i in range(4)]
    outcomes = {}
    for mode in MODES:
        for j,middle in enumerate((y,z)):
            data,shown = encode(iter((x,middle,w,pole)),mode)
            assert len(data)==(718 if mode=='Clear' else 956)
            np.testing.assert_array_equal(decode(data),shown)
            source = (x,middle,w,pole)
            recovered = replay(data,source,mode)
            np.testing.assert_allclose(recovered,shown,atol=2e-14,rtol=0)
            for ix in (0,5,254,612):
                changed = bytearray(data)
                changed[ix] ^= 1
                reject(replay,bytes(changed),source,mode)
            reject(replay,data+b'z',source,mode)
            reject(decode,data[:-1])
            reject(decode,data+b'x')
            reject(decode,b'\x04'+data[1:])
            reject(decode,b'')
            outcomes[mode,j] = data,shown
        a,b = [outcomes[mode,j][1] for j in (0,1)]
        np.testing.assert_array_equal(a[0],b[0])
        if mode in ('Independent','Preview'):
            np.testing.assert_array_equal(a[2:],b[2:])
        if mode=='Clear':
            np.testing.assert_array_equal(a[-1],pole)
        identical = [x]*4
        data,images = encode(identical,mode)
        np.testing.assert_array_equal(images,decode(data))
        if mode=='Independent':
            np.testing.assert_array_equal(images,np.broadcast_to(images[0],images.shape))
        np.testing.assert_allclose(replay(data,identical,mode),images,rtol=0,atol=2e-14)
        # Future inputs cannot change the first two records.
        other,_ = encode((x,y,pole,x),mode)
        assert other[:478]==outcomes[mode,0][0][:478]
    for j in (0,1):
        commit,a = outcomes['Commit',j]
        preview,b = outcomes['Preview',j]
        np.testing.assert_array_equal(a[:2],b[:2])
        assert commit[239]==1 and preview[239]==2
        assert commit[240:478]==preview[240:478]
    assert outcomes['Commit',0][0][478:717]!=outcomes['Commit',1][0][478:717]
    # Exchanging branches negates the signed field. A change in the other
    # branch has no effect on the current branch's bytes.
    for mode in MODES:
        records = ((x,y,w,pole), (x,z,y,pole))
        ab = [encode(branch,mode) for branch in records]
        ba = [encode(branch,mode) for branch in records[::-1]]
        for original,repeated in zip(ab,ba[::-1]):
            assert original[0]==repeated[0]
        np.testing.assert_array_equal(ab[1][1]-ab[0][1],ba[0][1]-ba[1][1])
    near = pole.copy()
    near[-1,0] = 1e-10
    raw,_ = encode((pole,pole,pole,near),'Clear')
    assert len(raw)==242 and raw[:4]==bytes([3,3,3,1])
    assert encode([pole]*4,'Clear')[0]==bytes([3]*4)
    reject(encode,[pole]*3,'Clear')
    reject(encode,[pole]*5,'Clear')
    reject(encode,[-pole]*4,'Independent')
    reject(encode,[pole]*4,'unsupported')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
    print('PASS causal prefixes, reset, preview, static maps, truncation and tags')
