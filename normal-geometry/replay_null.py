"""Fixed-fold reversal with common zero-contribution pairs held at unit weight."""
from contextlib import redirect_stdout
from io import StringIO
from fractions import Fraction
import numpy as np
from replay_balance import split,support,joint,verify,collect,encode,decode,gap


def mixture(a,b):
    # Exact sign at the minimizing kink for the supplied binary64 inputs.
    aa,bb = [list(map(Fraction.from_float,x.tolist())) for x in (a,b)]
    choices = [Fraction(0),Fraction(1)]
    choices.extend(y/(y-x) for x,y in zip(aa,bb,strict=True) if x*y<0)
    def curve(t):
        return [y+t*(x-y) for x,y in zip(aa,bb,strict=True)]
    t = min(choices,key=lambda z:sum(map(abs,curve(z))))
    return np.array(list(map(float,curve(t))))


def diagnose(x,groups,live):
    for j in groups:
        v = np.median(x[j])
        s = abs(x[j[live[j]]]-v).sum()+(~live[j]).sum()*abs(v)
        assert abs(s-abs(x[j]-v).sum())<1e-10
    out = []
    for movable in (np.ones(len(x),bool),live):
        idx = [j[movable[j]] for j in groups]
        med = max(abs(np.median(x[j])) for j in idx)
        signed = [abs(int(np.sign(x[j]).sum())) for j in idx]
        ties = [int((x[j]==0).sum()) for j in idx]
        slack = [t-q for t,q in zip(ties,signed,strict=True)]
        loss = abs(x).sum()-support(x,idx)
        assert loss>=-1e-10
        if min(slack)>=0:
            assert abs(loss)<1e-10
        assert (min(slack)>=0)==(abs(loss)<1e-12)
        out += [f'{med:.8e}',f'{max(0.,loss):.12f}',','.join(map(str,signed)),','.join(map(str,ties))]
    print(*out)


def main():
    rows = collect()
    from score import stages,alt
    with redirect_stdout(StringIO()):
        labels = stages.pairs.predictions()[0]
        np.testing.assert_array_equal(labels,alt.study.inputs()[1])
    groups = split(labels)
    data,ref = zip(*(rows['own',k] for k in ('main','both')),strict=True)
    axes = (slice(3),slice(3,4))
    def normalized(fields):
        x = np.stack([verify(fields,j)[0] for j in axes])
        assert min(x.sum(axis=1))>0
        return x/x.sum(axis=1,keepdims=True)
    original = normalized(ref)
    replay = {k:decode(encode(data,k,4),k,4)[0] for k in (12,13,14,16)}
    vectors = {k:normalized(y) for k,y in replay.items()}
    live = np.any(np.vstack([original,*vectors.values()])!=0,axis=0)
    subset = [j[live[j]] for j in groups]
    print('neutral',*(int((~live[j]).sum()) for j in groups))
    print('vector all_median loss imbalance ties movable_median loss imbalance ties')
    for label,x in zip(('N','R'),original,strict=True):
        print(label,end=' ')
        diagnose(x,groups,live)
    for k,(a,b) in vectors.items():
        print(k,end=' ')
        diagnose(mixture(a,b),groups,live)
    limits = [1/support(x,subset) for x in original]
    assert all(y>=1/support(x,groups)-1e-8 for x,y in zip(original,limits,strict=True))
    print('original thresholds',*(f'{x:.10f}' for x in limits))
    print('bits all_radius movable_radius residual example_radius N R replay_N replay_R')
    for k,(a,b) in vectors.items():
        prior = joint(a,b,groups)[0]
        h,u,_,err = joint(a,b,subset)
        assert h<=prior+1e-8 and not u[~live].any()
        if h<1:
            print(k,'unavailable')
            continue
        r = 1/h
        assert abs(max(gap(replay[k],1-r*u,j) for j in axes))<1e-8
        values = [1/prior,r,err]
        if r<min(1,*limits):
            s = (r+min(1,*limits))/2
            w = 1-s*u
            scores = [gap(x,w,j) for x in (ref,replay[k]) for j in axes]
            assert min(scores[:2])>0>max(scores[2:])
            values.extend([s,*scores])
        print(k,*(f'{x:.10f}' for x in values))


if __name__=='__main__':
    main()
