"""Independent toy checks for serialized reconstruction and the selection rule."""
from struct import unpack_from, pack as scalar
import numpy as np
from test_blocks import audit
from storage import layout, pack, reconstruct, factor
from measure import score, decision, PHASES, p95

SIZES = {'full':393600,'direct':73800,'anchored':73800,'centred':73864,'offset':73896}
IDS = {'full':range(16),'direct':(0,7,15),'anchored':(5,10,15)}
ZERO = (0.,0.,.09)


def independent_maps(x,name):
    if name in IDS:
        return x[list(IDS[name])], []
    n = 2 if name=='centred' else 3
    center = x.mean(0) if n==2 else np.broadcast_to(ZERO,x.shape[1:])
    y = (x-center).reshape(16,-1)
    # Recover the right vectors independently from the small Gram matrix.
    values,left = np.linalg.eigh(y@y.T)
    b = (left[:,-n:].T@y/np.sqrt(values[-n:,None]))[::-1].copy()
    for row in b:
        biggest = max(row,key=abs)
        if biggest<0:
            row *= -1
    approx = b.reshape(n,*x.shape[1:])
    if n==2:
        approx = np.concatenate(([center],approx))
    return approx, y@b.T


def check_blob(a,name):
    h,w = a.shape[1:3]
    blob = pack(a,name)
    ref,coef = independent_maps(a,name)
    stride = 24+24*(h//4)*(w//4)
    assert len(blob)==(16*stride if name=='full' else 3*stride+96)
    decoded = []
    pos = 0
    for image in ref:
        lo,hi = np.array(unpack_from('<6f',blob,pos)).reshape(2,3)
        np.testing.assert_array_equal([lo,hi],np.array([image.min((0,1)),image.max((0,1))],'f4'))
        values = audit(blob[pos+24:pos+stride],h,w)
        decoded.append(lo*(1-values)+hi*values)
        pos += stride
    keyframes = {}
    if name in IDS:
        keyframes.update(zip(IDS[name],decoded))
        if name=='anchored':
            keyframes[0] = np.broadcast_to(ZERO,(h,w,3))
    else:
        np.testing.assert_allclose(factor(a,name)[0],ref,atol=1e-12,rtol=0)
        for i,row in enumerate(coef):
            base = decoded[0].copy() if name=='centred' else np.broadcast_to(ZERO,(h,w,3)).copy()
            for v,m in zip(row,decoded[-len(row):]):
                assert blob[pos:pos+2]==scalar('<e',v)
                base += unpack_from('<e',blob,pos)[0]*m
                pos += 2
            keyframes[i] = base
    assert not any(blob[pos:])
    actual = reconstruct(blob,name,h,w)
    for j,got in enumerate(actual):
        left = max(k for k in keyframes if 2*k<=j)
        right = min(k for k in keyframes if 2*k>=j)
        expect = keyframes[left]
        if left!=right:
            expect = expect+(keyframes[right]-expect)*((j-2*left)/(2*right-2*left))
        np.testing.assert_allclose(got,expect,atol=5e-15,rtol=0)
    bad = [blob[:-1],scalar('<f',float('nan'))+blob[4:]]
    if name not in IDS:
        bad.append(blob[:3*stride]+scalar('<e',float('inf'))+blob[3*stride+2:])
    if pos<len(blob):
        bad.append(blob[:-1]+bytes([1]))
    for broken in bad:
        with np.testing.assert_raises(ValueError):
            reconstruct(broken,name,h,w)


def check_errors():
    a = np.zeros((31,2,2,3))
    a[1::2] = (.5,0.,.125)
    a[0] = (0.,0.,-1.)
    a[-1] = (0.,2.,2.)
    truth = np.broadcast_to((0.,0.,1.,.5),(31,2,2,4))
    got = score(a,truth)
    # A single change in the final step, linearly interpolated across 60 samples.
    expected = (30.,.375,0.,.5,90.,.5,2**.5,1.,4,8)
    np.testing.assert_allclose(got,expected,atol=1e-12,rtol=0)
    np.testing.assert_allclose(p95([0.,10.]),9.5)
    a[0,0,0,0] = np.inf
    with np.testing.assert_raises(ValueError):
        score(a,truth)


def check_rule():
    assert PHASES==tuple(range(72814,72822))
    rows = {(i,n):(k,k) for i in PHASES for n,k in [('centred',1.),('anchored',2.)]}
    assert decision(rows)[2]
    rows[PHASES[0],'centred'] = (1.,2.)
    assert decision(rows)[0]==7 and decision(rows)[2]
    rows[PHASES[0],'centred'] = (1.,2.1)
    assert decision(rows)[0]==7 and not decision(rows)[2]
    rows[PHASES[0],'centred'] = (2.,1.)
    rows[PHASES[1],'centred'] = (1.,2.)
    assert decision(rows)[0]==6 and not decision(rows)[2]


if __name__=='__main__':
    rng = np.random.default_rng(173)
    sample = rng.uniform(-.2,.2,(16,8,12,3))
    sample[...,2] += .5
    sample[0] = ZERO
    for method,size in SIZES.items():
        assert layout(method,128,128)[2:]==(size, max(size,73896))
        check_blob(sample,method)
    check_errors()
    check_rule()
    print('PASS five layouts, Gram factors, half weights, interpolation, errors and decision')
