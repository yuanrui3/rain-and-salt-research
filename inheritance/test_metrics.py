"""Small invented arrays only. No weather, state trajectory or fitted predictor."""
from math import dist, sqrt, fsum
from itertools import product

import numpy as np

from metrics import measure, classify


def scalar(paths, reference):
    n,_,k,d = reference.shape
    endpoints = np.zeros((4,2))
    losses = np.zeros((4,2))
    drift = np.zeros(4)
    counts = np.zeros((2,3),dtype=int)
    terms = np.zeros((2,6))
    for j,t in product(range(n),range(2)):
        scores = []
        for a in range(4):
            total = 0
            for u in range(k):
                ref = reference[j,:,u]
                y = paths[a,t,j,:,u]
                for branch in range(2):
                    endpoints[a,t] += dist(y[branch],ref[branch])/(2*k*n)
                total += dist(y[0]-ref[0],y[1]-ref[1])/k
                if t == 0:
                    late = paths[a,1,j,:,u]
                    drift[a] += dist(y[0]-late[0],y[1]-late[1])**2/(n*k)
            scores.append(total)
            losses[a,t] += total/n
        gap = scores[1]-scores[2]
        counts[t,0 if gap < -1e-9 else 1 if gap > 1e-9 else 2] += 1
        for u,c in product(range(k),range(d)):
            def residual(a):
                return fsum(sign*(paths[a,t,j,b,u,c]-reference[j,b,u,c])
                            for b,sign in enumerate((1,-1)))
            x,y,z = map(residual,(1,2,3))
            h = z-(x+y)
            terms[t] += np.array([x*x,y*y,h*h,(x+y)**2-x*x-y*y,
                                  (z-y)**2-x*x-h*h,(z-x)**2-y*y-h*h])/(n*k)
    return endpoints, losses, [sqrt(v) for v in drift], counts, terms


def check(y,ref):
    metrics = measure(y,ref)
    for a,b in zip(metrics,scalar(y,ref),strict=True):
        np.testing.assert_allclose(a,b,rtol=1e-9,atol=1e-11)
    for a,b in zip(metrics,measure(y[:,:,:,::-1],ref[:,::-1]),strict=True):
        np.testing.assert_allclose(a,b,rtol=1e-9,atol=1e-11)
    return metrics


def run():
    rng = np.random.default_rng(413)
    for n,k,d in product((1,5),(1,16),(1,3)):
        ref = rng.normal(size=(n,2,k,d))
        y = rng.normal(size=(4,2,*ref.shape))
        y[0] = ref
        check(y,ref)
    ref = np.zeros((1,2,1,1))
    y = np.zeros((4,2,*ref.shape))
    for p,s,z in product((-1,0,1),repeat=3):
        y[1:,:,0,0,0,0] = np.array([p,s,z])[:,None]
        _,loss,drift,counts,terms = check(y,ref)
        assert np.all(drift==0) and np.all(loss[3]==abs(z))
        assert np.all(terms[:,2]==(z-p-s)**2)
        if p == -s and p:
            assert np.all(terms[:,3]==-2)
        if abs(p) == abs(s):
            assert np.all(counts[:,2]==1)
    for row,expected in [([0,4,1,2],'prefix'),([0,2,5,3],'suffix'),
                         ([0,1,1,3],'neither'),([0,4,3,2],'neither'),
                         ([0,1e-9,0,1.],'neither'),([0,2e-9,0,1e-9],'neither')]:
        answer, savings = classify([row]*3)
        assert answer == expected
        np.testing.assert_array_equal(savings[0],[row[3]-row[2],row[3]-row[1]])
    assert classify([[0,1,2,3],[0,1,2,3],[0,2,1,3]])[0] == 'neither'
    print('PASS 8 shape fixtures, 27 scalar triples, branch swaps and seven decision cases')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
