"""Independent scalar signatures and exact all-subset collision counts."""
from collections import Counter
from itertools import combinations
from math import floor
import numpy as np
from codes import UV,scalar
from patch_read import P,N,MODES,CHANNELS,data,load_model,masks,seen,optimum,combine


def verify_material(mode,model):
    t = data(mode,model)
    rows = []
    for x in range(N):
        row = []
        for uv in UV:
            a,b,c,r = scalar(uv,x/255,mode)
            row.append(tuple(floor(127.5*(s+1)+.5) for s in (a,b,c))+(floor(255*r+.5),))
        rows.append(row)
    np.testing.assert_array_equal(t,rows)
    return t,rows


def sites(v):
    return tuple(i for i in range(P) if v>>i&1)


def winners(loss):
    options = sorted(sites(int(v)) for v in np.flatnonzero(loss==0))
    size = min(map(len,options))
    return [s for s in options if len(s)==size]


def check(t,rows,sl,h):
    bits,distinct = masks(t,sl,h)
    sig = []
    for i in range(N):
        indices = (i,) if h==0 else (i,i-1 if i else i,i+1 if i<N-1 else i)
        sig.append(tuple(tuple(rows[x][j][sl] for x in indices) for j in range(P)))
    counts = Counter(sig)
    assert distinct==len(counts)
    hist = np.zeros(1<<P,dtype=np.int64)
    for a,b in combinations(sig,2):
        agree = sum(1<<i for i in range(P) if a[i]==b[i])
        hist[agree] += 1
    full = sum(x*(x-1)//2 for x in counts.values())
    assert hist[-1]==full
    for i in range(P):
        parts = hist.reshape(-1,2,1<<i)
        parts[:,0,:] += parts[:,1,:]
    assert hist[0]==N*(N-1)//2
    for i in range(P):
        parts = hist.reshape(-1,2,1<<i)
        assert (parts[:,0,:]>=parts[:,1,:]).all()
    assert full==hist[0]-seen(bits,range(P)).bit_count()
    loss = hist-full
    assert winners(loss)==optimum(bits)
    return bits,loss


if __name__=='__main__':
    model = load_model()
    inputs = [verify_material(m,model) for m in MODES]
    for sl in CHANNELS.values():
        for h in (0,1):
            (a,x),(b,y) = [check(t,rows,sl,h) for t,rows in inputs]
            assert winners(x+y)==optimum(combine(a,b))
            for source,target,loss in ((a,b,y),(b,a,x)):
                picked = optimum(source)[0]
                v = sum(1<<i for i in picked)
                assert loss[v]==seen(target,range(P)).bit_count()-seen(target,picked).bit_count()
