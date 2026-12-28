"""A lamp relabelling can preserve every marginal failure count yet change the union."""
from itertools import product
from math import fsum, log, exp, isclose, isfinite
import numpy as np
from law import EPS, reduce_nights, statistics, family_counts


def test_bound(block,score):
    # Compress repeated rows first. Use a separate shift for each distinct row.
    gap,_,(upper,_,_,_) = score
    x = np.sign(gap)*block
    if np.mean(x.min(axis=1))>EPS:
        assert upper==-np.inf
        return
    rows,counts = np.unique(x,axis=0,return_counts=True)
    scale = np.max(abs(x))
    def evaluate(t):
        terms = []
        for row,n in zip(rows,counts,strict=True):
            anchor = min(row)
            z = fsum(exp(t*(anchor-v)/scale) for v in row)/len(row)
            terms.append(n*(log(z)+t*(EPS-anchor)/scale))
        return fsum(terms)/log(10)
    ref = min([0.]+[evaluate(2**(k/4)) for k in range(-80,65)])
    assert isfinite(upper) and isclose(ref,upper,abs_tol=1e-8)


def fixture(n):
    # Signed site errors in eighths. The two baseline sites give an absolute
    # gap of 3. Each exceptional night subtracts 2 for a single lamp.
    scenarios = {(2,'analytic'):[(3,7),(4,0),(8,8),(511,8)],
                 (10,'table'):[(20,0),(511,0)]}
    groups = [[],[]]
    for step,mode in product((2,10),('analytic','table','neural')):
        loss = np.zeros((512,12))
        loss[16,:] = abs(-3)-abs(1)+abs(2)-abs(-1)
        for night,lamp in scenarios.get((step,mode),[]):
            loss[night,lamp] += abs(1)-abs(-3)
        if mode=='table':
            loss *= -1
        block = reduce_nights(loss/(8*64),n)
        for j,d in enumerate((block[:,:8],block[:,8:])):
            result = statistics(d)
            test_bound(d,result)
            if n<512:
                groups[j].append(result[2][2])
            elif (step,mode,j)==(2,'analytic',1):
                assert d[511,0]==-2/512 and d[16,0]==3/512
    return groups


def check():
    assert family_counts(fixture(1))==(11,32)
    plane,outside = fixture(4)
    # Night 3 is in fold 0, night 4 in fold 1, night 8 in fold 2, night 511 in fold 3.
    expected = [(a==7 and b==0) or (b==0 and d==0)
                for a,b,c,d in product(range(8),repeat=4)]
    assert np.array_equal(np.logical_or.reduce(plane),expected)
    assert np.array_equal(np.logical_or.reduce(outside),
                          [c==0 and d==0 for a,b,c,d in product(range(4),repeat=4)])
    assert family_counts([plane,outside])==(120*256+16*(4096-120),8**4*4**4)
    # Permute two lights just for the 10-second table. Each individual
    # comparison retains its failure count but eight shared assignments are lost.
    other = plane.copy()
    other[4] = plane[4].reshape((8,)*4).take([1,0,2,3,4,5,6,7],axis=1).ravel()
    assert [a.sum() for a in other]==[a.sum() for a in plane]
    assert family_counts([other,outside])==(128*256+16*(4096-128),8**4*4**4)
    # The same permutation applied to every comparison preserves overlap.
    aligned = [m.reshape((8,)*4).take([1,0,2,3,4,5,6,7],axis=1).ravel() for m in plane]
    assert family_counts([aligned,outside])==family_counts([plane,outside])
    fixture(512)


if __name__=='__main__':
    check()
