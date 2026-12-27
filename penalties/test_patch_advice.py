"""Unrestricted partition minimization and direct query replay."""
from functools import lru_cache
from pathlib import Path
import numpy as np
from patch_advice import optimum


def exhaustive(m):
    @lru_cache(None)
    def cost(mask):
        return sum(min((mask&cut).bit_count(),(mask&~cut).bit_count())
                   for cut in ((1<<j)-1 for j in range(1,m)))
    @lru_cache(None)
    def solve(mask,k):
        if k==1:
            return cost(mask)
        if mask.bit_count()==k:
            return 0
        first = mask&-mask
        subset = mask
        best = m*m
        while subset:
            rest = mask^subset
            if subset&first and rest.bit_count()>=k-1:
                best = min(best,cost(subset)+solve(rest,k-1))
            subset = (subset-1)&mask
        return best
    for k in range(1,m+1):
        assert solve((1<<m)-1,k)==optimum(m,k)


def check():
    for m in (4,6,8,10):
        exhaustive(m)
    records = iter(Path(__file__).with_name('patch-advice.txt').read_text().splitlines())
    for m in (16,64,256,1024):
        truth = np.arange(m)[:,None]>=np.arange(1,m)
        for w in range(1,m):
            if m>64 and w!=2 and w&(w+1):
                continue
            starts = range(m-w) if m<=64 else {0,(m-w-1)//2,m-w-1}
            for i in starts:
                x = truth[:,i:i+w]
                code = x.sum(axis=1)
                assert len(set(code))==w+1
                np.testing.assert_array_equal(x,code[:,None]>=np.arange(1,w+1))
            assert next(records).split()==list(map(str,('window',m,w,len(starts),w+1,w.bit_length(),0)))
        for k in range(1,m+1):
            if k&(k-1) and (m,k)!=(1024,14):
                continue
            total = 0
            for j in range(k):
                group = truth[j*m//k:(j+1)*m//k]
                votes = group.sum(axis=0)
                total += np.minimum(votes,len(group)-votes).sum()
            assert next(records).split()==list(map(str,('uniform',m,k,total)))
    assert not list(records)


if __name__=='__main__':
    check()
