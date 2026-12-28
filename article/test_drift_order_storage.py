"""Check binary storage by scalar packing, then contrast the two time increments."""
from itertools import product
from struct import pack,unpack
from math import hypot
from collections import Counter
import numpy as np
from drift_order import HERE,surface
from drift_order_storage import evaluate,candidates


def convert(x,bits):
    fmt = '>e' if bits==16 else '>f'
    return np.array([unpack(fmt,pack(fmt,v))[0] for v in x.flat]).reshape(x.shape)


def gaps(w,control):
    i,k = np.indices((218,109))
    use = (k>0)&(i+2*k<218)
    i,k = i[use],k[use]
    order = np.lexsort((i,k))
    i,k = i[order],k[order]
    def length(a):
        return np.sqrt(np.einsum('ijk,ijk->i',a,a)/16)
    dry = w[i+k]-w[i]
    wet = w[i+2*k]-w[i+k]
    v = w[i+k+1]-w[i+k] if control=='B' else (w[i+2*k-1]-w[i+k])-dry
    return length(wet-dry)-length(v)


def labels(x):
    return ['A' if v< -1e-12 else 'R' if v>1e-12 else 'T' for v in x]


def check():
    records = (HERE/'drift-order-storage.txt').read_text().splitlines()[1:]
    assert len(records)==24
    results = iter(evaluate())
    seen = set()
    for mode,width,name,src,dst in candidates():
        decoded = convert(src,width)
        if name=='renormalized':
            decoded = np.array([[v/hypot(*v) for v in row] for row in decoded])
        np.testing.assert_allclose(decoded,dst,rtol=0,atol=4e-16)
        eps = max(hypot(*(x-y).ravel())/4 for x,y in zip(src,decoded,strict=True))
        for control in ('B','C'):
            p,d,c,m,e,safe,counts,old,new = next(results)
            key = mode,str(width),name,control
            assert key==(p,str(d),c,m) and key not in seen
            seen.add(key)
            a,b = gaps(src,control),gaps(decoded,control)
            np.testing.assert_allclose([a,b],[old,new],atol=1e-10,rtol=0)
            assert labels(a)==labels(old) and labels(b)==labels(new)
            table = Counter(zip(labels(a),labels(b),strict=True))
            r = records.pop(0).split()
            assert tuple(r[:4])==key and abs(float(r[4])-eps)<1e-15
            assert abs(e-eps)<1e-15 and int(r[5])==int(safe.sum())
            assert list(map(int,r[6:]))==[table[t] for t in product('ATR',repeat=2)]==list(counts)
            assert sum(table.values())==11772
    assert len(seen)==24 and not records


if __name__=='__main__':
    check()
