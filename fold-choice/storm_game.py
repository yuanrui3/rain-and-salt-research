"""A small cutting-plane game for three affine absolute-error criteria."""
from itertools import combinations
import numpy as np


def game(payoffs):
    # Enumerate supports of size at most three in the restricted zero-sum game.
    p=np.asarray(payoffs)
    p=p/max(np.max(abs(p)),1e-15)
    best=float('inf')
    worst=-best
    for size in range(1,min(3,len(p))+1):
        rows=np.array(list(combinations(range(len(p)),size)))
        for cols in combinations(range(3),size):
            r=p[rows][:,:,cols]
            for primal,block in [(True,r),(False,r.transpose(0,2,1))]:
                a=np.concatenate([np.ones_like(block[:,:,:1]),block[:,:,1:]-block[:,:,:1]],axis=2)
                a=a.transpose(0,2,1)
                ok=np.abs(np.linalg.det(a))>1e-14
                if not ok.any():
                    continue
                x=np.linalg.solve(a[ok],np.broadcast_to(np.eye(size)[:,0,None],(ok.sum(),size,1)))[...,0]
                valid=x.min(axis=1)>=-1e-9
                if not valid.any():
                    continue
                ids=rows[ok][valid]
                x=np.maximum(x[valid],0)
                x/=x.sum(axis=1,keepdims=True)
                if primal:
                    scores=np.einsum('ij,ijk->ik',x,p[ids]).max(axis=1)
                    i=np.argmin(scores)
                    if scores[i]<best:
                        best=scores[i]
                        mix=np.zeros(len(p))
                        mix[ids[i]]=x[i]
                else:
                    scores=(x@p[:,cols].T).min(axis=1)
                    i=np.argmax(scores)
                    if scores[i]>worst:
                        worst=scores[i]
                        support=np.zeros(3)
                        support[list(cols)]=x[i]
    return mix,support


def median_bound(x,d,support):
    roots=np.divide(-x,d,out=np.zeros_like(x),where=d!=0).reshape(len(x),-1)
    weights=(abs(d)*support[None,:,None]).reshape(len(x),-1)
    order=np.argsort(roots,axis=1)
    sums=np.take_along_axis(weights,order,axis=1).cumsum(axis=1)
    j=(sums>=sums[:,[-1]]/2).argmax(axis=1)
    w=np.clip(roots[np.arange(len(x)),order[np.arange(len(x)),j]],0,1)
    return abs(x+w[:,None,None]*d).mean(2)@support


def optimize(x,y,limits):
    assert x.shape==y.shape and x.shape[1]==3 and x.ndim==3
    d=y-x
    z=np.clip(np.divide(-x,d,out=np.zeros_like(x),where=d!=0),0,1)
    choices=np.column_stack([np.zeros(len(x)),np.ones(len(x)),z.reshape(len(x),-1)])
    values=abs(x[:,None]+choices[:,:,None,None]*d[:,None]).mean(-1)
    actions=[]
    payoffs=[]
    support=np.ones(3)/3
    lower=-np.inf
    upper=np.inf
    for _ in range(40):
        cost=values@support
        idx=np.arange(len(x)),cost.argmin(axis=1)
        best=values[idx]
        bound=best.mean(axis=0)@support-limits@support
        if bound>lower:
            lower=bound
            witness=support.copy()
        actions.append(choices[idx])
        payoffs.append(best.mean(0)-limits)
        mix,support=game(payoffs)
        coeff=mix @ np.array(actions)
        err=abs(x+coeff[:,None,None]*d).mean(axis=(0,2))
        if max(err-limits)<upper:
            upper=max(err-limits)
            solution=coeff.copy()
        if upper-lower<1e-12:
            break
    assert -1e-13<=upper-lower<1e-11,(lower,upper)
    assert min(witness)>=0 and abs(sum(witness)-1)<1e-13
    assert solution.min()>=-1e-13 and solution.max()<=1+1e-13
    alt=median_bound(x,d,witness)
    np.testing.assert_allclose(alt,(values@witness).min(1),rtol=0,atol=1e-11)
    assert abs(alt.mean()-limits@witness-lower)<1e-11
    return lower,upper,solution,witness


def tests():
    x=np.array([[[1.],[0.],[0.]]])
    y=x[:,[1,0,2]]
    for a,b,t,opt in [(x,y,.4,.1),(x,y,.6,-.1),(x,x,.8,.2)]:
        low,high,_,_=optimize(a,b,np.full(3,t))
        np.testing.assert_allclose([low,high],opt,rtol=0,atol=1e-11)
    mix,w=game(np.eye(3))
    np.testing.assert_allclose([mix,w],np.full((2,3),1/3),rtol=0,atol=1e-11)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    tests()
