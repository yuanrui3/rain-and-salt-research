"""Whole-storm weight sensitivity of a paired-arm RMS ranking."""
from itertools import product
from math import fsum,sqrt
import numpy as np
from own_cost import encode,decode,collect,delta


def threshold(d):
    s = fsum(d)
    if not s:
        return 0.
    if min(d)>=0 or max(d)<=0:
        return 1. if min(d)==0 or max(d)==0 else None
    return abs(s)/fsum(abs(x) for x in d)


def controls():
    for x in product(range(-2,3),repeat=4):
        r = threshold(x)
        for k in range(4):
            values = [sum(a*(4+k*b) for a,b in zip(x,c,strict=True))
                      for c in product((-1,1),repeat=4)]
            assert (min(values)<=0<=max(values))==(r is not None and k/4>=r)
    assert threshold([1,0])==1 and threshold([1,2]) is None


def components(fields,axis):
    a,b = [(delta(f)[...,axis]**2).sum(axis=(1,2)) for f in fields]
    def scalar(row):
        return fsum(((u-v)-(w-z))**2 for u,v,w,z in row[...,axis].reshape(4,-1).T)
    for rows,vector in zip(fields,(a,b),strict=True):
        np.testing.assert_allclose([scalar(row) for row in rows],vector,rtol=1e-13,atol=1e-28)
    return b-a


def gap(fields,w,axis):
    out = []
    for f in fields:
        a,b,c,d = np.moveaxis(f[...,axis],1,0)
        energy = ((a-b)-(c-d))**2
        out.append(sqrt(np.average(energy,axis=0,weights=w).sum()/16))
    return (out[1]-out[0])*1e6


def corner(d,r):
    return 1-r*np.sign(fsum(d))*np.sign(d)


def verify(fields,axis):
    d = components(fields,axis)
    r = threshold(d)
    assert r is not None and 0<r<1
    assert abs(gap(fields,corner(d,r),axis))<1e-9
    assert gap(fields,corner(d,.99*r),axis)*fsum(d)>0
    return d,r


def main():
    controls()
    rows = collect()
    data,ref = zip(*(rows['own',k] for k in ('main','both')),strict=True)
    print('channel bits original_radius replay_radius witness_radius original_gap replay_gap')
    for name,axis in [('normal',slice(3)),('rough',slice(3,4))]:
        d,r = verify(ref,axis)
        for bits in (12,13,14,16):
            replay = decode(encode(data,bits,4),bits,4)[0]
            e,s = verify(replay,axis)
            if fsum(d)*fsum(e)<0:
                radius = 0.
            elif s==r:
                print(name,bits,r,s,'unresolved')
                continue
            else:
                radius = (r+s)/2
            w = corner(d if r<s else e,radius)
            x,y = gap(ref,w,axis),gap(replay,w,axis)
            assert x*y<0
            print(name,bits,*(f'{v:.9f}' for v in (r,s,radius,x,y)))


if __name__=='__main__':
    main()
