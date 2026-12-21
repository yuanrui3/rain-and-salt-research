"""No replay inputs. Compare sorted residuals with every placement on small tiles."""
from itertools import permutations, product
import numpy as np
from rank import bounds, partitions, status, TOL


def cases():
    yield [0,1],[1,0],[0,1],[0,0]
    yield [4,4,0],[4,4,0],[1,3,2],[1,1,1]
    yield [-1,1,-1,1],[1,1,-1,-1],[1,-1,1,-1],[0,1,0,1]
    rng = np.random.default_rng(112)
    for n in range(1,8):
        for k in (1,2,3,n):
            for _ in range(3):
                a,b,t = rng.integers(-3,4,(3,n))
                yield a,b,t,rng.integers(0,k,n)


def exhaustive(a,b,t,g):
    groups = [[i for i,x in enumerate(g) if x==label] for label in set(g)]
    score = []
    for assignments in product(*(permutations(pos) for pos in groups)):
        y = list(t)
        for indices,perm in zip(groups,assignments):
            for i,j in zip(indices,perm):
                y[i] = t[j]
        score.append(tuple(sum((x-z)**2 for x,z in zip(v,y)) for v in (a,b)))
    diff = [x-y for x,y in score]
    sa,sb = zip(*score)
    return np.array([diff[0],min(diff),max(diff),min(sa)-min(sb)])/len(t), len(score)


def check():
    total = 0
    for n,case in enumerate(cases(),1):
        expected,count = exhaustive(*case)
        total += count
        a,b,t,g = map(np.asarray,case)
        result,(lo,hi) = bounds(a,b,t,g)
        np.testing.assert_allclose(result,expected,rtol=0,atol=8e-15)
        for label in set(g):
            for y in (lo,hi):
                assert sorted(y[g==label]) == sorted(t[g==label])
        if n == 1:
            assert result == (-1.,-1.,1.,0.)
        if np.array_equal(a,b):
            assert not any(result)
    for incoming in (False,True):
        for side in (1,2,4,8,17):
            lookup = {}
            codes = partitions(incoming,side)
            for i,code in enumerate(codes):
                if i<208:
                    x,y = divmod(i,13)
                    x += incoming
                else:
                    x,y = divmod(i-208,12)
                    y += incoming
                key = (i<208,x//side,y//side)
                assert lookup.setdefault(code,key)==key
            assert len(codes)==412 and len(lookup)==len(set(lookup.values()))
            if side==1:
                assert len(lookup)==412
            if side==17:
                assert len(lookup)==2
    assert status(-TOL,TOL)=='tie' and status(-2*TOL,TOL)=='one_sided'
    assert status(-2*TOL,2*TOL)=='either' and status(0,2*TOL)=='one_sided'
    assert status(2*TOL,3*TOL)=='higher' and status(-3*TOL,-2*TOL)=='lower'
    for call in (lambda: status(1,0), lambda: status(0,np.nan),
                 lambda: partitions(0,2), lambda: partitions(True,3),
                 lambda: bounds(t,t,t,t[:-1]), lambda: bounds(t,t,t,t*np.nan)):
        try:
            call()
        except ValueError:
            continue
        raise AssertionError('invalid case accepted')
    print('PASS',n,'invented cases,',total,'placements, ten partitions, ties and malformed inputs')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check()
