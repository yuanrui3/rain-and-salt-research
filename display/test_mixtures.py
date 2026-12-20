"""Exact fixture for the local two-light reduction and its independent dual."""
from fractions import Fraction as Q
from itertools import combinations, product
import numpy as np
import mixtures as m


def edges(a,b):
    vals = [abs(x)-abs(y) for x,y in zip(a,b)]
    for i,j in combinations(range(len(a)),2):
        if b[i]*b[j] < 0:
            w = Q(b[j],b[j]-b[i])
            assert 0<w<1 and w*b[i]+(1-w)*b[j]==0
            vals.append(abs(w*a[i]+(1-w)*a[j]))
    return max(vals)


def cert(a,b):
    candidates = []
    for s in (-1,1):
        ts = {Q(-1),Q(1)}
        for i,j in combinations(range(len(b)),2):
            if b[i]!=b[j]:
                x = Q(s*(a[i]-a[j]),b[i]-b[j])
                if abs(x)<=1:
                    ts.add(x)
        candidates.append(min(max(s*x-t*y for x,y in zip(a,b)) for t in ts))
    return max(candidates)


def exact():
    assert edges((1,1),(-2,2))==1
    assert edges((-2,2),(1,1))==1
    assert edges((2,0,2),(0,0,0))==2
    assert edges((2,2,2),(2,2,2))==0
    cases = 0
    records = []
    for rows in product(product((-2,0,1),repeat=3),repeat=2):
        a,b = rows
        lower,upper = -edges(b,a),edges(a,b)
        assert lower<=upper==cert(a,b) and lower==-cert(b,a)
        assert edges(a[::-1],b[::-1])==upper
        assert edges(a+a[:1],b+b[:1])==upper
        for i in range(5):
            for j in range(5-i):
                p=(i,j,4-i-j)
                score = lambda x: abs(sum(v*w for v,w in zip(x,p)))
                assert 4*lower<=score(a)-score(b)<=4*upper
        records.append((a,b,lower,upper))
        cases+=1
    a,b,l,h = (np.asarray(v,float) for v in zip(*records))
    for perm in ((0,1,2),(2,0,1),(1,2,0),(0,1,2,0)):
        x,y = a[:,perm],b[:,perm]
        m.t.check(m.maximize(x,y)[0],h)
        m.t.check(m.maximize(y,x)[0],-l)
    # Neither pure light favors b. Mixing them equally makes a less accurate.
    x = np.array([[1.,1.]])
    y = np.array([[-2.,2.]])
    best,p = m.maximize(x,y)
    assert np.all(abs(x)-abs(y)<0) and best[0]==1
    m.t.check(p,[[.5,.5]])
    print('PASS',cases,'rational cases with pure, pair, dual and interior checks')


def variation():
    # Weights are integer counts with denominator four.
    weights = [p for p in product(range(5),repeat=3) if sum(p)==4]
    effects = list(product((-3,0,2),repeat=3))
    equality = count = 0
    for p,q in product(weights,repeat=2):
        # Numerator of total variation with denominator four.
        move = sum(abs(x-y) for x,y in zip(p,q))//2
        for e in effects:
            shift = sum((x-y)*z for x,y,z in zip(p,q,e))
            limit = move*(max(e)-min(e))
            assert abs(shift)<=limit
            equality += int(limit>0 and abs(shift)==limit)
            count+=1
    # Concentrate one unit of probability mass at opposite ends of
    # each error range. Align all four signs for each method.
    signs = [-1,1,1,-1]
    a = [(0,s,0) for s in signs]
    b = [(s,0,0) for s in signs]
    def score(branches,w):
        return abs(sum(s*sum(t*z for t,z in zip(row,w))
                       for row,s in zip(branches,signs)))
    gap = lambda p: score(a,p)-score(b,p)
    C = sum(max(row)-min(row) for row in a+b)
    for moved in range(5):
        assert gap((4-moved,moved,0))-gap((4,0,0))==moved*C
    assert equality>0
    print('PASS',count,'single branch inequalities,',equality,'nonzero equalities and 5 joint sharp cases')


def controls():
    for sign in (-1,1):
        a = sign*2.
        assert m.decision(a,a,a,0.)==('robust',1.)
        assert m.decision(a,-2.,2.,1.)==('reversed',0.)
        assert m.decision(a,min(0.,a),max(0.,a),3.)==('unresolved',0.)
        outcome,radius = m.decision(a,a,a,4.)
        assert outcome=='robust' and radius==(2.-m.EPS)/4.
    assert m.decision(0.,-1.,1.,2.)==('raw_tie',0.)
    zero = np.zeros((1,2,2,1,3))
    pred = zero.copy()
    pred[0,:,1,0,:] = [0.,.25,.5]
    assert m.ranges(pred,zero)==1.
    assert not m.t.checked_contrast(pred).any()


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    exact()
    variation()
    controls()
