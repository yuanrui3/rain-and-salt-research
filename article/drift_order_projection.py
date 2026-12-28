"""Coordinate and radial decompositions on the predeclared folds."""
from functools import lru_cache
from fractions import Fraction as F
from hashlib import sha256
from math import fsum
import numpy as np
from drift_order_folds import HERE,predictions,paths,SCALE

PLAN = 'facc8ed479414715914bd5dd29713a02e69efcc06ec8111932ec713144d12f67'
N = 164*16


def compare(a,n,b):
    # Compare a/sqrt(n) with b/(2*SCALE) exactly.
    if a<0:
        return -compare(-a,n,-b)
    if b<0:
        return 1
    x = (2*SCALE*a)**2
    y = n*b*b
    return int(x>y)-int(x<y)


@lru_cache(None)
def cell(q):
    return tuple(int(float(v)*SCALE) for v in
                 (np.nextafter(np.float16(q),np.float16(-np.inf)),np.float16(q),
                  np.nextafter(np.float16(q),np.float16(np.inf))))


def inside(a,n,q):
    lo,mid,hi = cell(q)
    even = int(np.float16(q).view(np.uint16))%2==0
    l,r = compare(a,n,lo+mid),compare(a,n,hi+mid)
    return (l>0 or (l==0 and even)) and (r<0 or (r==0 and even))


@lru_cache(None)
def rounded(v):
    xyz = [int(x*SCALE) for x in v]
    n = sum(t*t for t in xyz)
    assert n>0
    result = []
    for a in xyz:
        q = float(np.float16(a/n**0.5))
        if not inside(a,n,q):
            direction = np.inf if compare(a,n,2*cell(q)[1])>0 else -np.inf
            q = float(np.nextafter(np.float16(q),np.float16(direction)))
        assert inside(a,n,q)
        result.append(q)
    return tuple(result)


def delta(x):
    return (x[:,:,2]-x[:,:,3])-(x[:,:,0]-x[:,:,1])


def coordinates(x):
    d = delta(x)
    return [(fsum((b*b).flat)-fsum((a*a).flat))/N for a,b in d.transpose(3,0,1,2)]


def integer_scores(x):
    d = (delta(x)*SCALE).astype(np.int64)
    return tuple(sum(int(y)**2 for y in z.flat) for z in d)


def decompose(raw):
    u = raw/np.sqrt((raw*raw).sum(axis=-1,keepdims=True))
    du,de = delta(u),delta(raw-u)
    def gap(terms):
        return (fsum(terms[1].flat)-fsum(terms[0].flat))/N
    return gap(du*du),2*gap(du*de),gap(de*de)


def inspect(k,x):
    p = dict(paths(x))
    raw,rep = p['raw'],p['repack']
    keys,ids = np.unique(raw.reshape(-1,3),axis=0,return_inverse=True)
    ideal = np.array([rounded(tuple(map(float,v))) for v in keys])[ids.reshape(-1)].reshape(raw.shape)
    moved = np.any(raw!=rep,axis=-1)
    changed = np.any(delta(raw)!=delta(rep),axis=-1)
    touched = moved.any(axis=2)
    assert not np.any(changed & ~touched)
    unique_changed = len(np.unique(raw[moved],axis=0))
    a,b = integer_scores(raw)
    c,d = integer_scores(rep)
    radial = decompose(raw)
    exact = F(b-a,N*SCALE*SCALE)
    assert abs(float(exact)-sum(radial))<=1e-18
    counts = [len(keys),unique_changed,*moved.sum(axis=(1,2,3)),*changed.sum(axis=(1,2)),
              *(touched & ~changed).sum(axis=(1,2)),*(raw!=rep).sum(axis=(0,1,2,3)),
              *(raw!=ideal).sum(axis=(0,1,2,3)),*(rep!=ideal).sum(axis=(0,1,2,3)),
              c-a,d-b,(d-c)-(b-a)]
    terms = [*coordinates(x),*coordinates(p['wide']),*coordinates(raw),*radial]
    return counts,terms


def main():
    assert __debug__ and sha256((HERE/'DriftOrderProjectionPlan.md').read_bytes()).hexdigest()==PLAN
    print('k distinct moved_keys moved_main moved_both contrast_main contrast_both cancel_main cancel_both',
          'rep_x rep_y rep_z ideal_x ideal_y ideal_z mismatch_x mismatch_y mismatch_z',
          'integer_delta_main integer_delta_both integer_delta_gap',
          'base_x base_y base_z wide_x wide_y wide_z raw_x raw_y raw_z unit cross radial')
    totals = []
    for k,x,_ in predictions():
        counts,terms = inspect(k,x)
        print(k,*counts,*(f'{t:.14e}' for t in terms))
        totals.append(counts)
    for label,rows in [('original',totals[:1]),('reassigned',totals[1:])]:
        print(label,'assignments_nonzero',*(sum(v!=0 for v in col) for col in zip(*rows,strict=True)))


if __name__=='__main__':
    main()
