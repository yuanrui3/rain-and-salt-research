"""Fixed site prediction payloads with separate coverage bytes per schedule."""
import numpy as np
from predicted_replay_score import inputs
from replay_cost import parameters,pack,read,SHAPES,COUNT,support
from frost_budget import material,delta,quality,passes


def encode(data,bits,width):
    j = np.column_stack([row[0] for row in data])
    f = np.column_stack([row[1] for row in data])
    assert j.shape==f.shape==(164,8)
    np.testing.assert_array_equal(j,j.astype('u1'))
    raw = bytearray(parameters(width))
    n = (1<<bits)-1
    for gates,frost in zip(j,f,strict=True):
        raw.extend(gates.astype('u1').tobytes())
        word = 0
        for x in frost:
            assert 0<=x<=1
            word = (word<<bits)+int(np.floor(x*n+.5))
        raw.extend(word.to_bytes(bits,'big'))
    return bytes(raw)


def decode(raw,bits,width):
    size = width*COUNT
    if len(raw)!=size+164*(8+bits):
        raise ValueError('length')
    p = np.frombuffer(raw[:size],dtype='<f'+str(width)).astype(float)
    weights = []
    for shape in SHAPES:
        k = int(np.prod(shape))
        weights.append(p[:k].reshape(shape))
        p = p[k:]
    assert not len(p)
    rec = np.frombuffer(raw[size:],dtype='u1').reshape(164,8+bits)
    j = rec[:,:8]
    codes = np.unpackbits(rec[:,8:],axis=1).reshape(164,8,bits) @ (1<<np.arange(bits-1,-1,-1))
    f = codes/((1<<bits)-1)
    g = np.array([support(int(t)) for t in j.flat]).reshape(164,8)
    z = np.empty((164,8,16,9))
    z[...,:8] = weights[-1]
    z[...,8] = 2*f[...,None]-1
    for i in (0,2):
        z = np.tanh(z @ weights[i]+weights[i+1])
    z = np.clip(z @ weights[4]+weights[5],-1.5,1.5)
    scale = (g*f)[...,None]
    v = np.ones_like(z)
    v[...,:2] = .14*scale[...,None]*z[...,:2]
    v /= np.linalg.norm(v,axis=-1,keepdims=True)
    rough = .09+.42*scale+.16*scale*z[...,2]
    return np.split(np.concatenate((v,rough[...,None]),axis=-1),2,axis=1),j,codes


def collect():
    rows = {}
    for path,arm,_,j,g,ref,f,_ in inputs():
        for source,byte,mask in [('own',j,g),('ref',ref,np.vectorize(lambda t:support(int(t)))(ref))]:
            entry = (byte,f,mask)
            y = material((f,None,mask),'continuous',path=='Second')
            if path=='First':
                rows[source,arm] = entry,y
            else:
                first,target = rows[source,arm]
                np.testing.assert_array_equal(first[0],byte)
                np.testing.assert_allclose(target,y,atol=1e-12,rtol=0)
    return rows


def rms(z):
    return np.sqrt(np.mean(np.sum(z[...,:3]**2,axis=-1))),np.sqrt(np.mean(z[...,3]**2))


def compare(tag,x,y):
    energy = []
    flags = []
    for arm,a,b in zip(('main','both'),x,y,strict=True):
        row = quality(a,b)
        d,e = delta(a),delta(b)
        scale,after,error = map(rms,(d,e,e-d))
        np.testing.assert_allclose(np.divide(error,scale),row[2:4],rtol=1e-11,atol=1e-13)
        energy.append([*scale,*after])
        flags.append(passes(row))
        print(tag,arm,*(f'{v:.10e}' for v in [*row[:4],*scale,*error,*after]),flags[-1])
    n,r,u,v = np.subtract(energy[1],energy[0])
    print(tag,'gap',*(f'{t:.10e}' for t in (n,r,u,v)),int(n*u<0),int(r*v<0))
    return all(flags)


def main():
    rows = collect()
    arms = ('main','both')
    targets = {s:[rows[s,k][1] for k in arms] for s in ('own','ref')}
    print('source width bits bytes arm angle rough relN relR baseN baseR errN errR replayN replayR pass')
    print('gap rows show baseN baseR replayN replayR reversedN reversedR')
    compare('ref-to-own 0 0 0',targets['ref'],targets['own'])
    for s in ('ref','own'):
        data = [rows[s,k][0] for k in arms]
        for width in (4,8):
            good = []
            for bits in range(8,17):
                if s=='ref':
                    j = data[0][0][:,:2]
                    for t,_,_ in data:
                        np.testing.assert_array_equal(t,np.tile(j,(1,2)))
                    raw = pack([(f,None,g) for _,f,g in data],j,bits,width)
                    fields = read(raw,bits,width,2)
                else:
                    raw = encode(data,bits,width)
                    fields,j,codes = decode(raw,bits,width)
                    np.testing.assert_array_equal(j,np.column_stack([t for t,_,_ in data]))
                    for i in range(164):
                        offset = 1043*width+i*(8+bits)
                        word = int.from_bytes(raw[offset+8:offset+8+bits],'big')
                        for k in range(8):
                            assert raw[offset+k]==j[i,k]
                            code = (word>>(bits*(7-k)))&((1<<bits)-1)
                            assert code==codes[i,k]==int(data[k//4][1][i,k%4]*((1<<bits)-1)+.5)
                assert len(raw)==1043*width+164*(bits+(8 if s=='own' else 2))
                if width==8:
                    for (_,f,g),field in zip(data,fields,strict=True):
                        np.testing.assert_allclose(material((f,None,g),bits,True),field,atol=1e-12,rtol=0)
                if compare(f'{s} {width} {bits} {len(raw)}',targets[s],fields):
                    good.append((bits,len(raw)))
            print('passing',s,width,*good)


if __name__=='__main__':
    main()
