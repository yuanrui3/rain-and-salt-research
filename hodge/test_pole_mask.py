"""A sign reversal with identical streams and identical pole flags."""
from math import sin
import numpy as np
from pole_mask import POLE, display, flags, read
import pole_mask as codec
from test_normal_pair import reject
from test_visit_example import surface, read_border
from visit_stream import encode, decode
from visit_audit import replay


def bits():
    plane = surface(0,0)
    assert flags(plane)==bytes([255]*27+[31])
    for i in range(221):
        other = plane.copy()
        other[i,0] = 1e-16
        raw = flags(other)
        assert int.from_bytes(raw,'little')==(1<<221)-1-(1<<i)
        assert np.flatnonzero(~read(raw)).tolist()==[i]
    raw = flags(plane)
    for bit in (32,64,128):
        reject(read,raw[:-1]+bytes([bit]))
    reject(read,raw[:-1])
    reject(read,raw+b'x')
    reject(flags,plane[:-1])
    reject(flags,plane*0)
    reject(flags,plane*np.nan)
    for mode in ('Clear','Independent','Commit','Preview'):
        branch = (plane,surface(0,.07),surface(.1,0),plane)
        raw,shown = encode(branch,mode)
        packed = codec.write(iter(branch),mode)
        assert packed==raw+b''.join(flags(n) for n in branch)
        np.testing.assert_array_equal(codec.decode(packed,False),shown)
        for i in range(4):
            j = len(raw)+(i+1)*28-1
            bad = packed[:j]+bytes([packed[j]|128])+packed[j+1:]
            reject(codec.decode,bad,False)
            reject(codec.decode,bad,True)
        reject(codec.decode,packed[:-1])
        reject(codec.decode,packed+b'x')


def witness(h,b):
    a = 7*h
    zero = surface(0,0)
    middle = surface(a,0)
    full = surface(a,b)
    raw,side,changes = [],[],[]
    for t in (0,b/4,b/2,3*b/4,b):
        source = [zero,middle,full,surface(0,t)]
        data,shown = encode(source,'Commit')
        assert list(read_border(data))==[(0,0,0),(a,7,0),(b,0,7),(a,-7,0)]
        np.testing.assert_array_equal(decode(data),shown)
        np.testing.assert_allclose(replay(data,source,'Commit'),shown,atol=2e-14,rtol=0)
        block = b''.join(flags(v) for v in source)
        assert len(data)==956 and len(block)==112
        assert codec.write(source,'Commit')==data+block
        np.testing.assert_array_equal(codec.decode(data+block,False),shown)
        raw.append(data)
        side.append(block)
        np.testing.assert_allclose(shown[-1],surface(0,b),atol=2e-15,rtol=0)
        saved = shown.copy()
        corrected = display(shown[-1],block[-28:])
        np.testing.assert_array_equal(codec.decode(data+block)[-1],corrected)
        np.testing.assert_array_equal(display(shown[-1],block[-28:],False),shown[-1])
        np.testing.assert_array_equal(saved,shown)
        if not t:
            np.testing.assert_array_equal(corrected,zero)
            baseline = shown[-1]
            continue
        np.testing.assert_array_equal(shown[-1],corrected)
        true = source[-1]-zero
        pre = np.linalg.norm((shown[-1]-baseline)-true)
        post = np.linalg.norm((corrected-zero)-true)
        np.testing.assert_allclose([pre,post],[2*sin(t/2),2*sin((b-t)/2)],
                                   rtol=0,atol=2e-15)
        gain = np.linalg.norm(baseline-zero)**2/2
        assert gain>0
        changes.append(post**2-pre**2)
    assert len(set(raw))==1 and len(set(side[1:]))==1 and side[0]!=side[1]
    assert changes[0]>0 and abs(changes[1])<1e-15 and max(changes[2:])<0


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    bits()
    for h in (1/16,1/32,1/64):
        for k in (1,2,3):
            witness(h,k*h/8)
    print('PASS 221 flag positions and nine sets of indistinguishable histories')
