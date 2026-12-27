"""One-row frost refinements at a fixed diagnostic weighting."""
import numpy as np
from replay_repair import fixture,energy
from replay_source import collect,render,encode,gap


def cell(code):
    return np.maximum(0,(code-.5)/8191),np.minimum(1,(code+.5)/8191)


def patch(raw,x,k,kind):
    assert len(raw)==7616
    original = np.floor(x*8191+.5).astype(int)
    lo,hi = cell(original)
    assert np.all((lo<=x)&(x<=hi))
    if kind=='replace':
        bits = k+13
        codes = np.floor(x*((1<<bits)-1)+.5).astype(int)
        target = codes/((1<<bits)-1)
    else:
        bits = k
        n = 1<<k
        codes = np.minimum(n-1,np.floor(n*(x-lo)/(hi-lo)).astype(int))
        target = lo+(hi-lo)*((codes+.5)/n)
        assert np.all((target>lo)&(target<hi))
        assert np.all(np.floor(target*8191+.5)==original)
    assert min(codes.flat)>=0 and max(codes.flat)<1<<bits
    out = np.empty_like(x)
    for i,row in enumerate(codes):
        payload = bytes([i])+int(''.join(format(v,f'0{bits}b') for v in row),2).to_bytes(bits,'big')
        assert len(payload)==bits+1
        j = payload[0]
        offset = 4172+j*21+8
        old = int.from_bytes(raw[offset:offset+13],'big')
        word = int.from_bytes(payload[1:],'big')
        for col in range(8):
            q = (old>>(13*(7-col)))&8191
            assert q==original[j,col]
            v = (word>>(bits*(7-col)))%2**bits
            assert v==codes[j,col]
            if kind=='replace':
                y = v/(2**bits-1)
            else:
                a,b = cell(q)
                y = a+(b-a)*((v+.5)/2**bits)
            out[j,col] = y
    np.testing.assert_array_equal(out,target)
    assert out.min()>=0 and out.max()<=1
    return out,bits+1


def flags(w,base,y):
    a,b = energy(base,w),energy(y,w)
    total = a.sum(axis=1,keepdims=True)+b-a
    answer = np.all(total[1]>total[0],axis=1)
    for i in range(len(w)):
        actual = base.copy()
        actual[:,i] = y[:,i]
        scores = [gap(actual,w,j) for j in (slice(3),slice(3,4))]
        assert answer[i]==(min(scores)>0)
    return answer


def main():
    w,low,high = fixture()
    rows = collect()
    data = [rows['own',k][0] for k in ('main','both')]
    raw = encode(data,13,4)
    x = np.column_stack([r[1] for r in data])
    oracle = flags(w,low,high)
    assert oracle.sum()==8 and not flags(w,low,low).any()
    print('oracle',oracle.sum(),'base',0)
    print('family extra_bits bytes successes shared_oracle lost_from_previous gained mean_error peak_error')
    for kind in ('replace','add'):
        previous = np.zeros(len(w),bool)
        for k in (1,2,3):
            z,cost = patch(raw,x,k,kind)
            y = np.stack(render([(c,u,g) for (c,_,g),u in zip(data,np.split(z,2,axis=1),strict=True)],4,False))
            ok = flags(w,low,y)
            error = abs(z-x)
            print(kind,k,cost,ok.sum(),(oracle&ok).sum(),(previous&~ok).sum(),(ok&~previous).sum(),
                  f'{error.mean():.8e}',f'{error.max():.8e}')
            previous = ok


if __name__=='__main__':
    main()
