"""Check indicator probes, quadratic coefficients and cancellation by direct grouping."""
from itertools import combinations
from math import fsum,hypot
from pathlib import Path
import numpy as np
from drift_order_pairs import get_fields,store,channel
from drift_order_keys import tests,relation,weights


def verify_vectors(a,b):
    # Unit indicators and pairwise sums determine the whole quadratic form.
    keys = sorted(set(a+b))
    u = [a.count(k) for k in keys]
    assert sum(u)==4
    def basis(row):
        return [int(row[2]==k)-int(row[0]==k)+int(row[1]==k)-int(row[3]==k) for k in keys]
    x,y = basis(a),basis(b)
    same = all(i*j==v*w for i,v in zip(x,y,strict=True) for j,w in zip(x,y,strict=True))
    # A set of keys mapped to one and the rest to zero. Translation
    # restores a fixed closed value without affecting the contrast.
    witness = None
    for size in (1,2):
        for group in combinations(keys,size):
            def score(row):
                return abs((int(row[2] in group)-int(row[3] in group))-
                           (int(row[0] in group)-int(row[1] in group)))
            if score(a)!=score(b):
                witness = group
                break
        if witness:
            break
    assert same==(witness is None)
    return 'other' if not same else 'zero' if not any(x) else 'equal' if x==y else 'opposite'


def grouping(row,before,after):
    total = np.zeros_like(before[0])
    error = []
    for k in set(row):
        delta = np.zeros_like(total)
        for j,sign in enumerate((-1,1,1,-1)):
            if row[j]==k:
                total += sign*before[j]
                delta += sign*(after[j]-before[j])
        error.append(hypot(*delta.ravel())/4)
    return hypot(*total.ravel())/4,fsum(error)


def check():
    fields,support,keys = get_fields(True)
    states = [verify_vectors(a,b) for a,b in zip(*keys,strict=True)]
    for i,n in enumerate(support):
        for arm in keys:
            assert sum(k[0]>0 for k in arm[i])==2*n
            assert all(k[0] or k[1]==0 for k in arm[i])
        if n==0:
            assert states[i]=='zero'
    rows = (Path(__file__).parent/'drift-order-keys.txt').read_text().splitlines()[1:]
    for line,item in zip(rows,tests(fields,support,keys),strict=True):
        bits,c,kinds,old,masks,grouped,prior = item
        assert states==kinds
        r = line.split()
        assert r[:3]==[str(bits),c,'164']
        assert list(map(int,r[3:7]))==[states.count(k) for k in ('zero','equal','opposite','other')]
        assert int(r[7])==sum(k=='other' and v==0 for k,v in zip(kinds,old,strict=True))
        for j,arm in enumerate(keys):
            x = channel(fields[j],c)
            y = store(x,bits,c)
            actual = [grouping(row,b,a) for row,b,a in zip(arm,x,y,strict=True)]
            np.testing.assert_allclose(actual,np.column_stack((prior[j],grouped[j])),rtol=0,atol=1e-14)
        for entry,mask in zip(r[8:],masks,strict=True):
            assert list(map(int,entry.split('/')))==[mask.sum(),(mask&(old==0)).sum(),
                                                      (mask&(old!=0)).sum(),mask.sum()-masks[0].sum()]
    a,b = [1,2,3,4],[2,1,4,3]
    assert relation(weights(a),weights(b))==verify_vectors(a,b)=='opposite'


if __name__=='__main__':
    check()
