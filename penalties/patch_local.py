"""Local uniform index for a heat-conditioned packed frost byte."""
from bisect import bisect_left,bisect_right
from math import floor
import numpy as np
from patch_bits import fixture,load_model,study
from patch_normal import forecast

MAX = 65535


def bounds(h,f):
    if h>=0:
        if f!=0:
            raise ValueError('liquid')
        return 0,0
    t = min(1.,-float(h)/1.6)
    d = t*t*(3.-2.*t)
    def code(j):
        return floor(255*(.85*(j/MAX)*d)+.5)
    a = bisect_left(range(MAX+1),f,key=code)
    b = bisect_right(range(MAX+1),f,key=code)-1
    if a>b:
        raise ValueError('empty range')
    return a,b


def encode(r,bits,lo,hi):
    i = np.clip(np.floor(np.asarray(r)*MAX+.5).astype(np.int64),lo,hi)
    return ((i-lo)<<bits)//(hi-lo+1)


def decode(c,bits,lo,hi):
    v = np.asarray(c)
    if v.dtype.kind not in 'iu' or np.any((v<0)|(v>=1<<bits)):
        raise ValueError('bad word')
    v = v.astype(np.int64)
    m = hi-lo+1
    first = (v*m+(1<<bits)-1)>>bits
    end = ((v+1)*m+(1<<bits)-1)>>bits
    if np.any(first>=end):
        raise ValueError('unused')
    return lo+(first+end-1)//2


def branch(q,e):
    h,r = q
    f = int(study.SURFACE.packed(q)[2])
    a,b = bounds(h,f)
    grid = np.arange(a,b+1)/MAX
    raw = forecast(q,e,np.r_[grid,r])[0] if h<0 else np.repeat(forecast(q,e,np.array([0.]))[0],2,axis=0)
    exact = 1+int(np.any(np.diff(raw[:-1],axis=0),axis=1).sum())
    assert (raw[1:-1]>=raw[:-2]).all()
    results = []
    for scheme,(lo,hi) in enumerate(((a,b),(0,MAX) if h<0 else (0,0))):
        stats = []
        for bits in range(17):
            decoded = decode(encode(np.r_[grid,r],bits,lo,hi),bits,lo,hi)
            start = np.r_[0,1+np.flatnonzero(np.diff(decoded[:-1]))]
            inds = np.r_[start,np.r_[start[1:],len(grid)]-1,len(grid)]
            idx = decoded[inds]
            bad = (idx<a)|(idx>b)
            if bad.any():
                other = forecast(q,e,idx/MAX)[0]
            else:
                other = raw[idx-a]
            errors = abs(raw[inds].astype(int)-other).max(axis=1)
            stats.append([int(bad[:-1].any()),errors[:-1].max(),int(bad[-1]),errors[-1]])
        results.append(stats)
    return (exact-1).bit_length(),np.array(results)


def main():
    model = load_model()
    z,_,events = fixture(model)
    records = [branch(q,e) for q,e in zip(z,events['cold'])]
    for scheme in (0,1):
        data = np.stack([x[scheme] for n,x in records])
        for bits,m in enumerate(data.transpose(1,0,2)):
            print('summary',scheme,bits,*(v for j in (0,2) for v in (m[:,j].sum(),sum(m[:,j+1]>0),m[:,j+1].max())))
        for i,(m,(n,_)) in enumerate(zip(data,records)):
            print('family',scheme,i,n,*(next((j for j,x in enumerate(m[:,k]) if x<=t),'-')
                  for k in (1,3) for t in (0,1)))


if __name__=='__main__':
    main()
