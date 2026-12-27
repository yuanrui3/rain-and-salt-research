"""Serialize the neural arrays, site features, reference support and frost."""
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from score import stages,alt,recover
from state_replay import support
from frost_budget import material,quality,passes
from tile_reuse import take

SHAPES = ((9,24),(24,),(24,24),(24,),(24,3),(3,),(16,8))
KEYS = ('w1','b1','w2','b2','w3','b3')
COUNT = sum(int(np.prod(shape)) for shape in SHAPES)


def parameters(width):
    uv = np.array([(x,y) for x in range(1,8,2) for y in range(1,8,2)])/8
    angles = uv @ stages.WAVES.T*(2*np.pi)+np.random.default_rng(100).random(4)*(2*np.pi)
    arrays = [stages.S.MODEL[k] for k in KEYS]+[np.column_stack((np.sin(angles),np.cos(angles)))]
    assert tuple(a.shape for a in arrays)==SHAPES
    return b''.join(a.astype('<f'+str(width)).tobytes() for a in arrays)


def pack(inputs,j,bits,width):
    raw = parameters(width)
    n = 2**bits-1
    gate = np.array([support(int(z)) for z in j.flat]).reshape(164,2)
    words = [j]
    for f,_,g in inputs:
        np.testing.assert_allclose(np.tile(gate,(1,2)),g,atol=1e-12,rtol=0)
        words.append(np.floor(f*n+.5).astype(int))
    pieces = []
    for row in np.column_stack(words):
        pieces.extend(format(int(t),'08b') for t in row[:2])
        pieces.extend(format(int(t),f'0{bits}b') for t in row[2:])
    stream = ''.join(pieces)
    assert len(stream)==164*(16+4*bits*len(inputs))
    return raw+int(stream,2).to_bytes(len(stream)//8,'big')


def read(raw,bits,width,arms):
    stride = 16+4*bits*arms
    base = width*COUNT
    if len(raw)!=base+164*stride//8:
        raise ValueError('length')
    parameters = np.frombuffer(raw[:base],dtype='<f'+str(width)).astype(np.float64)
    arrays = []
    offset = 0
    for shape in SHAPES:
        end = offset+int(np.prod(shape))
        arrays.append(parameters[offset:end].reshape(shape))
        offset = end
    stream = raw[base:]
    flat = np.unpackbits(np.frombuffer(stream,dtype=np.uint8)).reshape(164,stride)
    codes = flat[:,16:].reshape(164,arms,4,bits) @ (1<<np.arange(bits-1,-1,-1))
    coverage = np.packbits(flat[:,:16],axis=1)
    for i in reversed(range(164)):
        pos = i*stride
        assert take(stream,pos,16)==int.from_bytes(coverage[i].tobytes(),'big')
        for k,x in enumerate(codes[i].flat):
            assert take(stream,pos+16+k*bits,bits)==x
    mask = np.array([support(int(t)) for t in coverage.flat]).reshape(164,2)
    result = []
    for arm in range(arms):
        frost = codes[:,arm]/(2**bits-1)
        h = np.empty((164,4,16,9))
        h[...,:8] = arrays[-1]
        h[...,8] = 2*frost[...,None]-1
        for i in (0,2,4):
            h = h @ arrays[i]+arrays[i+1]
            if i!=4:
                h = np.tanh(h)
        gate = (np.tile(mask,(1,2))*frost)[...,None]
        h = h.clip(-1.5,1.5)
        vector = np.ones_like(h)
        vector[...,:2] = .14*gate[...,None]*h[...,:2]
        vector /= np.linalg.norm(vector,axis=-1,keepdims=True)
        rough = .09+.42*gate+.16*gate*h[...,2]
        result.append(np.concatenate((vector,rough[...,None]),axis=-1))
    return result


def main():
    with redirect_stdout(StringIO()):
        inputs = recover()
        j = alt.S.packed(alt.study.inputs()[2])[...,0]
    assert j.shape==(164,2) and np.array_equal(j,j.astype(np.uint8))
    print('width bits arm single joint angle rough normal_error rough_error pass')
    for width in (8,4):
        good = []
        for bits in range(8,17):
            raw = pack([inputs[k][0] for k in ('main','both')],j,bits,width)
            combined = read(raw,bits,width,2)
            try:
                read(raw[:-1],bits,width,2)
            except ValueError as e:
                assert str(e)=='length'
            else:
                raise AssertionError('truncation')
            ok = True
            for name,y in zip(('main','both'),combined,strict=True):
                a,b = inputs[name]
                single = pack([a],j,bits,width)
                np.testing.assert_allclose(read(single,bits,width,1)[0],y,rtol=0,atol=1e-12)
                if width==8:
                    np.testing.assert_allclose(material(b,bits,True),y,rtol=0,atol=1e-12)
                active = a[2][:,:2].max(axis=1)>0
                assert active.sum()==101
                row = quality(material(a,'continuous',False)[active],y[active])
                print(width,bits,name,len(single),len(raw),*(f'{v:.10f}' for v in row[:4]),passes(row))
                ok &= bool(passes(row))
            if ok:
                good.append((len(raw),bits))
        print('minimum',width,*(min(good) if good else ['none']))


if __name__=='__main__':
    main()
