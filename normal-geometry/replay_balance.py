"""Joint ranking reversal with fixed storm mass by group."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
import numpy as np
from replay_joint import solve
from replay_margin import collect,encode,decode,verify,gap


def split(labels):
    return [np.flatnonzero(labels==g) for g in np.unique(labels)]


def extreme(x,groups):
    u = np.zeros(len(x))
    for idx in groups:
        order = idx[np.argsort(x[idx],kind='stable')]
        n = len(idx)//2
        u[order[:n]] = -1
        u[order[len(idx)-n:]] = 1
    return u


def support(x,groups):
    return sum(abs(x[...,j]-np.median(x[...,j],axis=-1,keepdims=True)).sum(axis=-1)
               for j in groups)


def joint(a,b,groups,brute=False):
    roots = [0.,1.]
    for idx in groups:
        i,j = np.triu_indices(len(idx),1)
        left = b[idx[i]]-b[idx[j]]
        right = a[idx[i]]-a[idx[j]]
        k = left*right<0
        roots.extend(left[k]/(left[k]-right[k]))
    t = np.unique(roots)
    x = b+t[:,None]*(a-b)
    scores = support(x,groups)
    if brute:
        corners = np.array([u for u in product((-1,0,1),repeat=len(a))
                            if all(sum(u[i] for i in j)==0 for j in groups)])
        np.testing.assert_allclose(scores,(x@corners.T).max(axis=1),atol=1e-12,rtol=0)
    k = scores.argmin()
    h = scores[k]
    # Midpoints on adjacent open segments avoid tie-breaking at the kink.
    def side(j):
        return extreme((x[k]+x[j])/2,groups)
    if k==0:
        u = side(1)
    elif k==len(t)-1:
        u = side(k-1)
    else:
        l,r = side(k-1),side(k+1)
        p,q = (a-b)@l,(a-b)@r
        assert p<=1e-8 and q>=-1e-8
        w = np.clip(-p/(q-p),0,1) if q!=p else .5
        u = (1-w)*l+w*r
    residual = max(abs(min(a@u,b@u)-h),abs(x[k]@u-h),
                   max(abs(sum(u[j])) for j in groups),max(abs(u))-1)
    assert residual<1e-8
    return h,u,t[k],residual


def controls():
    for a,b,g in [([2,0],[0,2],[0,0]),([3,0,1],[0,2,1],[0,0,0]),
                  ([1,1,0,4,0],[2,2,1,5,1],[0,0,0,1,2]),
                  ([1,2,3,4],[4,3,1,2],[0,0,1,1])]:
        h,_,t,_ = joint(np.array(a,float),np.array(b,float),split(np.array(g)),True)
        if len(a)==2:
            assert t==.5 and h==0


def main():
    controls()
    rows = collect()
    from score import stages,alt
    with redirect_stdout(StringIO()):
        folds = stages.pairs.predictions()[0]
        other = alt.study.inputs()[1]
    np.testing.assert_array_equal(folds,other)
    assert len(folds)==164 and len(np.unique(folds))==4
    data,ref = zip(*(rows['own',k] for k in ('main','both')),strict=True)
    axes = (slice(3),slice(3,4))
    def vectors(fields):
        v = [verify(fields,j)[0] for j in axes]
        assert all(x.sum()>0 for x in v)
        return [x/x.sum() for x in v]
    original = vectors(ref)
    print('fold sizes',*(len(j) for j in split(folds)))
    print('groups bits N_bound R_bound joint_radius mixture primal_residual dual_residual example_radius original_N original_R replay_N replay_R')
    for bits in (12,13,14,16):
        fields = decode(encode(data,bits,4),bits,4)[0]
        a,b = vectors(fields)
        prev = solve(a,b)[0]
        old = [1/abs(x).sum() for x in original]
        for labels in (np.zeros_like(folds),folds):
            groups = split(labels)
            bounds = []
            for d in original:
                s = support(d,groups)
                assert abs(d@extreme(d,groups)-s)<1e-8
                bounds.append(1/s)
            assert all(y>=x-1e-8 for x,y in zip(old,bounds,strict=True))
            h,u,t,res = joint(a,b,groups)
            if h<1:
                print(len(groups),bits,'unavailable',h)
                continue
            r = 1/h
            assert r>=prev-1e-8
            prev,old = r,bounds
            assert min(1-r*u)>=-1e-8
            assert abs(max(gap(fields,1-r*u,j) for j in axes))<1e-8
            primal = max(abs(min(a@u,b@u)-h),max(abs(sum(u[j])) for j in groups),max(abs(u))-1)
            dual = abs((t*a+(1-t)*b)@u-h)
            assert max(primal,dual,res)<1e-8
            result = [*bounds,r,t,primal,dual]
            if r<min(*bounds,1):
                s = (r+min(*bounds,1))/2
                w = 1-s*u
                scores = [gap(x,w,j) for x in (ref,fields) for j in axes]
                assert min(scores[:2])>0>max(scores[2:])
                result.extend([s,*scores])
            print(len(groups),bits,*(f'{x:.12f}' for x in result))


if __name__=='__main__':
    main()
