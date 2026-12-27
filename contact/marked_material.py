"""Exact labels at the last depth of a counterfactual dose sequence."""
from itertools import product
from statistics import median
import numpy as np
from anchor_phase import replay
from marked_sequence import aggregate

STEPS = (0,1,8,64)


def words(z):
    # Encode equal tokens by equal bytes, regardless of their numeric order.
    code = {v:i for i,v in enumerate(dict.fromkeys(z))}
    text = bytes(code[v] for v in z)
    edges = [i for i in range(len(z)-1) if z[i]!=z[i+1]]
    unique = {text[i:j+2] for ix,i in enumerate(edges) for j in edges[ix:]}
    return len(code),len(unique),sum(len(z)+1-len(v) for v in unique)


def count(n,k,features):
    c,w,p = features
    if not k:
        return c+p
    a,b = aggregate(n,k-1)
    return c+p*a+b*w


def labels(mode,seed):
    uv = np.repeat(replay.UV,256,axis=0)
    depth = np.tile(np.arange(256)/255,len(replay.UV))
    values = replay.evaluate(uv,depth,seed,depth>0,replay.NET,mode=mode)
    values[:,:3] = (values[:,:3]+1)/2
    codes = np.floor(values*255+.5).astype(int).reshape(221,256,4)
    assert codes.min()>=0 and codes.max()<=255
    return codes


def main():
    for mode,seed in product(('neural','reference'),(142,251)):
        codes = labels(mode,seed)
        for name,sl in [('rough',slice(3,4)),('normal',slice(0,3)),('joint',slice(0,4))]:
            stats = [words([tuple(x) for x in table[:,sl]]) for table in codes]
            for k in STEPS:
                base = sum(aggregate(255,k))
                sizes = [count(255,k,f) for f in stats]
                assert all(1<=v<=base for v in sizes)
                savings = [(base-1).bit_length()-(v-1).bit_length() for v in sizes]
                print(mode,seed,name,k,min(savings),median(savings),max(savings),savings.count(0),flush=True)


if __name__=='__main__':
    main()
