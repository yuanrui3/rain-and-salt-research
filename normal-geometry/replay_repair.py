"""Count whole-pair frost restorations at a fixed, previously selected weighting."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations
from math import comb
import numpy as np
from replay_source import render,collect,encode,decode,split,verify,support,joint,gap


def fixture():
    rows = collect()
    from score import stages,alt
    with redirect_stdout(StringIO()):
        labels = stages.pairs.predictions()[0]
        np.testing.assert_array_equal(labels,alt.study.inputs()[1])
    groups = split(labels)
    data,ref = zip(*(rows['own',k] for k in ('main','both')),strict=True)
    axes = (slice(3),slice(3,4))
    def norm(fields):
        d = np.stack([verify(fields,j)[0] for j in axes])
        return d/d.sum(axis=1,keepdims=True)
    decoded = decode(encode(data,13,4),13,4)[0]
    h,u,_,_ = joint(*norm(decoded),groups)
    bound = min(1/support(x,groups) for x in norm(ref))
    w = 1-u*((1/h+bound)/2)
    low,high = [np.stack(render(data,4,v)) for v in (True,False)]
    np.testing.assert_allclose(decoded,low,rtol=0,atol=1e-12)
    for a,b in [(low,[-.041403374,-.270031767]),(high,[.224942354,.521779605])]:
        np.testing.assert_allclose([gap(a,w,j) for j in axes],b,rtol=0,atol=1e-8)
    return w,low,high


def energy(y,w):
    d = (y[:,:,0]-y[:,:,1])-(y[:,:,2]-y[:,:,3])
    square = (d*d).sum(axis=2)
    return np.stack((square[:,:,:3].sum(axis=2),square[:,:,3]),axis=-1)*w[None,:,None]/(16*w.sum())


def hybrid(low,high,w,ids):
    y = low.copy()
    y[:,ids] = high[:,ids]
    a,b = energy(low,w),energy(high,w)
    score = np.sqrt(a.sum(axis=1)+(b[:,ids]-a[:,ids]).sum(axis=1))
    direct = np.array([gap(y,w,j) for j in (slice(3),slice(3,4))])
    np.testing.assert_allclose(direct,1e6*(score[1]-score[0]),atol=1e-9,rtol=0)
    assert min(direct)>0
    return direct


def search(w,low,high):
    a,b = energy(low,w),energy(high,w)
    start = (a[1]-a[0]).sum(axis=0)
    change = (b[1]-b[0])-(a[1]-a[0])
    n = len(w)
    assert n==164
    first = None
    print('k subsets both_positive upper_N upper_R min_abs_squared_gap')
    for k in range(4):
        upper = start+np.sort(change,axis=0)[::-1][:k].sum(axis=0)
        total = passed = 0
        peak = np.full(2,-np.inf)
        closest = np.inf
        for subset in combinations(range(n),k):
            x,y = start
            for i in subset:
                x += change[i,0]
                y += change[i,1]
            peak[0] = max(peak[0],x)
            peak[1] = max(peak[1],y)
            closest = min(closest,abs(x),abs(y))
            total += 1
            if x>0 and y>0:
                passed += 1
                if first is None:
                    first = list(subset)
        assert total==comb(n,k)
        np.testing.assert_allclose(peak,upper,rtol=1e-12,atol=1e-24)
        print(k,total,passed,*(f'{x:.8e}' for x in (*upper,closest)))
    if first is None:
        print('minimum exceeds three')
    else:
        print('first',len(first),*(f'{x:.9f}' for x in hybrid(low,high,w,first)))


if __name__=='__main__':
    search(*fixture())
