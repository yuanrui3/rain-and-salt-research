"""Independent bit planes, scalar interval validation and lengths."""
from pathlib import Path
import numpy as np
from patch_codec import dictionary,encode,decode,N,K,SIZES
from test_patch_range import direct,fixture,load_model


def planes(values,bits):
    x = np.asarray(values,dtype=np.int64)
    pieces = []
    for start in range(0,len(x),16384):
        block = (x[start:start+16384,None]>>np.arange(bits))&1
        pieces.append(np.packbits(block.astype(np.uint8),bitorder='little').tobytes())
    return b''.join(pieces)


def reject(data,layout,full):
    try:
        decode(data,layout,full)
    except ValueError:
        return
    raise AssertionError('accepted invalid stream')


def check():
    tables = dictionary()
    starts,reps = tables
    grid = np.arange(N)
    labels = np.repeat(np.arange(K),np.diff(starts+[N]))
    expected = np.asarray(reps)[labels]
    np.testing.assert_array_equal(expected[expected],expected)
    _,_,events = fixture(load_model())
    for step in (0,10):
        for r in (0.,.5,1.):
            for e in events.values():
                l = direct(e,step,r)[1:].max(axis=0)
                assert np.all(l[np.maximum(grid,expected)]<=np.minimum(grid,expected))
    xs = [grid,grid[::-1],np.random.default_rng(817).permutation(grid)]
    xs += [grid[:k] for k in range(18)]
    for x in xs:
        data = encode(x,'direct')
        assert data==len(x).to_bytes(4,'little')+planes(x,14)
        np.testing.assert_array_equal(decode(data,'direct')[2],x)
    reject(b'','direct',False)
    reject(b'\x01\0\0\0'+planes([N],14),'direct',False)
    reject(b'\x01\0\0\0\0\x80','direct',False)
    rows = iter(Path(__file__).with_name('patch-codec.txt').read_text().splitlines())
    for layout in ('array','bitmap'):
        def block(seq):
            return planes(seq,14) if layout=='array' else planes(np.isin(grid,seq),1)
        for full in (False,True):
            header = (block(starts) if full else b'')+block(reps)
            for x in xs:
                data = encode(x,layout,tables,full)
                assert data==len(x).to_bytes(4,'little')+header+planes(labels[x],12)
                a,b,y = decode(data,layout,full)
                assert a==(starts if full else None) and b==reps
                np.testing.assert_array_equal(y,expected[x])
                if full:
                    assert encode(y,layout,(a,b),True)==data
            one = b'\x01\0\0\0'+header
            reject(one,layout,full)
            reject(one+planes([K],12),layout,full)
            reject(one+b'\0\x80',layout,full)
            reject(one+b'\0\0\0',layout,full)
            reject(bytes(4+len(header)),layout,full)
            if layout=='bitmap':
                reject(bytes(4)+header[:-1]+b'\x80',layout,full)
            if full:
                bad = starts.copy()
                bad[0] = 1
                reject(bytes(4)+block(bad)+block(reps),layout,full)
            meta = next(rows).split()
            assert meta[:2]==[layout,str(int(full))]
            cost,first,lasting = map(int,meta[2:])
            assert cost==len(header)
            delta = [int(np.ceil(1.75*i))-int(np.ceil(1.5*i))-cost for i in range(lasting+20)]
            assert first==next(i for i,x in enumerate(delta) if x>0)
            assert lasting==1+max(i for i,x in enumerate(delta) if x<=0)
            for n in SIZES:
                x = np.arange(n)%N
                total = 4+cost+len(planes(labels[x],12))
                baseline = 4+len(planes(x,14))
                assert list(map(int,next(rows).split()))==[n,total-4-cost,total,baseline]
    assert not list(rows)


if __name__=='__main__':
    check()
