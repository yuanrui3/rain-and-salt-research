"""Expected loss with equal flag error probabilities and paired histories."""
import numpy as np

CASES = ('exclusive','independent','shared','smallest','largest')
GRID = np.arange(513)/1024
EPS = 1e-10


def inputs(loss,weights):
    x,w = np.asarray(loss,float),np.asarray(weights,float)
    if (x.ndim!=2 or x.shape[1]!=4 or w.shape!=(len(x),) or
            not np.isfinite(x).all() or not np.isfinite(w).all() or
            (x<0).any() or (w<0).any() or abs(w.sum()-1)>1e-12):
        raise ValueError('expected nonnegative losses in order 00,10,01,11 and unit weights')
    return x,w


def curves(loss,weights):
    x,w = inputs(loss,weights)
    a,b,c,d = x.T
    center = w @ a
    slope = w @ (b+c-2*a)
    mixed = a+d-b-c
    delta = w @ mixed
    return np.array([[center,slope,0],
                     [center,slope,delta],
                     [center,slope+delta,0],
                     [center,slope+w @ np.minimum(mixed,0),0],
                     [center,slope+w @ np.maximum(mixed,0),0]])


def evaluate(coef,p):
    p = np.asarray(p,float).reshape(-1)
    if not np.isfinite(p).all() or (p<0).any() or (p>0.5).any():
        raise ValueError('outside error grid')
    return coef @ np.array([np.ones_like(p),p,p**2])


def direct(loss,weights,p):
    x,w = inputs(loss,weights)
    if not 0<=p<=.5:
        raise ValueError('outside error grid')
    def mean(q):
        masses = np.array([1-2*p+q,p-q,p-q,q])
        assert min(masses)>=0 and abs(masses.sum()-1)<1e-12
        return x @ masses
    disjoint,shared,independent = mean(0),mean(p),mean(p*p)
    np.testing.assert_allclose(independent,(1-p)*disjoint+p*shared,rtol=0,atol=1e-12)
    return np.array([disjoint,independent,shared,np.minimum(disjoint,shared),
                     np.maximum(disjoint,shared)]) @ w


def stats(y,base):
    good = y < base-EPS
    bad = y > base+EPS
    loss = np.flatnonzero(~good)
    return (int(loss[0]) if len(loss) else 'none', int(np.sum(good[1:]!=good[:-1])),
            int((~(good|bad)).sum()))


def questions(values,base):
    ex,ind,shared,_,worst = values
    first = (ind<base-EPS)&(worst>=base-EPS)
    other = ((ex<base-EPS)&(shared>base+EPS))|((shared<base-EPS)&(ex>base+EPS))
    return tuple((int(np.flatnonzero(test)[0]) if test.any() else 'none',int(test.sum()))
                 for test in (first,other))
