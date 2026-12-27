"""Offline storm-row refinement for a uniform two-channel sign requirement."""
from itertools import combinations,islice
from math import comb
import numpy as np
from replay_patch import patch
from replay_source import collect,encode,render,gap,components
from replay_exact import integers,contributions

RADII = (100,120,125,130,134,140)  # thousandths
AXES = (slice(3),slice(3,4))


def fixture():
    rows = collect()
    data = [rows['own',k][0] for k in ('main','both')]
    raw = encode(data,13,4)
    x = np.column_stack([r[1] for r in data])
    z,cost = patch(raw,x,3,'add')
    assert len(raw)==7616 and cost==4
    q = np.floor(8191*x+.5)/8191

    def evaluate(f):
        return np.stack(render([(c,v,g) for (c,_,g),v in zip(data,np.split(f,2,axis=1),strict=True)],4,False))

    def rebuild(ids):
        f = q.copy()
        f[list(ids)] = z[list(ids)]
        return evaluate(f)
    return np.stack([evaluate(f) for f in (x,q,z)]),rebuild


def scores(fields):
    floats = np.array([[components(y,j) for j in AXES] for y in fields])
    exact = [contributions(y,[1]*164) for y in integers(fields)]
    return floats,exact


def corners(fields,r):
    out = []
    for axis in AXES:
        d = components(fields,axis)
        w = 1-r*np.sign(d)/1000
        x = gap(fields,w,axis)
        assert np.sign(x)==np.sign(sum(d*w))
        out.append(x)
    return out


def extrema(raw,rad):
    return raw-rad*abs(raw)/1000


def exact_min(rows,rad):
    return [[1000*x-rad*abs(x) for x in row] for row in rows]


def sweep(r,v,exact):
    _,base,patches = extrema(v,r)
    start = base.sum(axis=1)
    change = (patches-base).T
    b,p = [exact_min(y,r) for y in exact[1:]]
    a,z = map(sum,zip(*b,strict=True))
    changes = [(j-x,k-y) for (x,y),(j,k) in zip(b,p,strict=True)]
    first = None
    result = []
    for size in range(4):
        best = start+np.sort(change,axis=0)[::-1][:size].sum(axis=0)
        upper = np.full(2,-np.inf)
        it = combinations(range(164),size)
        tested = valid = 0
        while batch:=list(islice(it,8192)):
            values = start+change[np.asarray(batch,dtype=int)].sum(axis=1)
            upper = np.maximum(upper,values.max(axis=0))
            decisions = []
            for group in batch:
                x,y = a,z
                for key in group:
                    i,j = changes[key]
                    x += i
                    y += j
                decisions.append((x>0,y>0))
            np.testing.assert_array_equal(values>0,decisions)
            good = np.flatnonzero(np.all(values>0,axis=1))
            if len(good) and first is None:
                first = batch[good[0]]
            tested += len(batch)
            valid += len(good)
        assert tested==comb(164,size)
        np.testing.assert_allclose(best,upper,atol=1e-22,rtol=1e-12)
        result.append(valid)
    return result,first


def main():
    fields,rebuild = fixture()
    v,exact = scores(fields)
    np.testing.assert_array_equal(rebuild(()),fields[1])
    np.testing.assert_array_equal(rebuild(range(164)),fields[2])
    prev = [comb(164,k) for k in range(4)]
    print('per_mille target_N target_R base_N base_R counts_0_1_2_3 bytes corner_N corner_R')
    for r in RADII:
        margin = extrema(v,r).sum(axis=2)
        for i in (0,1):
            signs = [sum(col)>0 for col in zip(*exact_min(exact[i],r),strict=True)]
            np.testing.assert_array_equal(margin[i]>0,signs)
            np.testing.assert_array_equal(np.array(corners(fields[i],r))>0,signs)
        prefix = [r,*[f'{x:.9e}' for x in margin[:2].flat]]
        if min(margin[0])<=0:
            print(*prefix,'ineligible')
            continue
        count,witness = sweep(r,v,exact)
        assert all(x<=y for x,y in zip(count,prev,strict=True))
        prev = count
        if witness is None:
            print(*prefix,*count,'more_than_three')
            continue
        y = rebuild(witness)
        mixed = fields[1].copy()
        mixed[:,list(witness)] = fields[2][:,list(witness)]
        np.testing.assert_array_equal(mixed,y)
        gaps = corners(y,r)
        assert min(gaps)>0
        print(*prefix,*count,7616+4*len(witness),*(f'{x:.9f}' for x in gaps))


if __name__=='__main__':
    main()
