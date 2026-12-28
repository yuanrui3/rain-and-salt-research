"""Allow one independently chosen finite time for each registered coordinate."""
from itertools import product
import numpy as np
from rank_sweep import options,table,measure
from rank_repair import masks
from rank_time import TIMES,PIX,panels


def envelopes(bank):
    # Axes are history, candidate, position and endpoint.
    out = np.empty((2,96,64,2),dtype=int)
    codes = np.empty((2,96,64),dtype=object)
    holes = 0
    for h,i,p in np.ndindex(codes.shape):
        allowed = set()
        for t in TIMES:
            a,b = bank[t][h][i][-1][p][0]
            allowed.update(range(a,b+1))
        out[h,i,p] = min(allowed),max(allowed)
        holes += max(allowed)-min(allowed)+1-len(allowed)
        codes[h,i,p] = sum(1<<c for c in allowed)
    return out,codes,holes


def gap(out,z):
    x,y = out[:,:,list(z),:]
    return np.maximum(x[:,None,:,0]-y[:,:,1],y[:,:,0]-x[:,None,:,1])


def main():
    bank = panels()
    raw = masks(bank)
    designs = options(raw)
    out,codes,holes = envelopes(bank)
    exact = (codes[0,:,None,:]&codes[1])!=0
    for p in range(64):
        bit = np.uint64(1<<p)
        assert np.array_equal(exact[:,:,p],np.logical_or.reduce([(v&bit)==0 for v in raw.values()]))
    print('missing_codes',holes)
    print('positions union_matches hull_matches worst_gap')
    for z in [PIX]+designs:
        values = gap(out,z)
        margin = values.max(axis=2)
        union = exact[:,:,list(z)].all(axis=2)
        assert not (union&(margin>0)).any()
        prior = measure(table(raw,z))[-1]
        assert not prior&~int.from_bytes(np.packbits(union,bitorder='little').tobytes(),'little')
        print(','.join(map(str,z)),int(union.sum()),int((margin<=0).sum()),int(margin.min()))
        if z==designs[0]:
            for i,j in product(range(96),repeat=2):
                delta = [max(out[h,i if h==0 else j,p,0]-out[1-h,j if h==0 else i,p,1]
                             for h in (0,1)) for p in z]
                assert delta==values[i,j].tolist()
            i,j = np.unravel_index(margin.argmin(),margin.shape)
            p = z[values[i,j].argmax()]
            print('closest',*divmod(int(i),6),*divmod(int(j),6),p,*out[0,i,p],*out[1,j,p])
            count = (values>0).sum(axis=2)
            print('least_separators',count.min(),int((count==count.min()).sum()))


if __name__=='__main__':
    main()
