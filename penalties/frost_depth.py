"""Finite frost grids and changes to the ranking of two fitted arms."""
from fractions import Fraction as F
from math import floor, fsum, sqrt
from unittest.mock import patch
import numpy as np
import timing_precision as prior

s = prior.s
enc = prior.enc
CONFIG = ('neural','reference')
DEPTHS = range(8,17)


def code(x,b):
    if not 0<=x<=1 or b not in DEPTHS:
        raise ValueError('expected unit frost and depth in 8..16')
    n,d = float(x).as_integer_ratio()
    return (2*n*((1<<b)-1)+d)//(2*d)


def grid(x,b):
    values = [code(v,b) for v in x.flat]
    assert values==[floor(F(float(v))*((1<<b)-1)+F(1,2)) for v in x.flat]
    return np.array(values).reshape(x.shape)


def drift(x):
    z = (x[:,2]-x[:,3])-(x[:,0]-x[:,1])
    first = np.sqrt(np.mean(np.sum(z*z,axis=-1),axis=1))
    other = []
    for sample in x:
        cells = [a.ravel().tolist() for a in sample]
        other.append(sqrt(fsum(fsum((c,-a,b,-d))**2
                                for a,b,c,d in zip(*cells,strict=True))/len(sample[0])))
    np.testing.assert_allclose(first,other,atol=1e-14,rtol=0)
    return first,np.asarray(other)


def labels(fields):
    result = []
    for col in (slice(3,4),slice(0,3)):
        (a,u),(b,v) = (drift(field[...,col]) for field in fields)
        out = s.direction(b,a)
        check = [1 if x-y>1e-9 else -1 if x-y< -1e-9 else 0 for x,y in zip(v,u,strict=True)]
        assert np.array_equal(out,check)
        result.append(out)
    return np.column_stack(result)


def inputs():
    capture = enc.M.measure()
    with patch.object(enc.M,'measure',return_value=capture):
        old,keep = prior.replay()
    ref,rc,_,cases = capture
    assert np.array_equal(rc[:,:2],rc[:,2:])
    raw = [enc.frost(cases[a][0],'continuous') for a in enc.MODELS]
    packed = [cases[a][2] for a in enc.MODELS]
    def read(frost):
        return labels([enc.M.render(x,rc,'neural')[0] for x in frost])
    for name,source in [('continuous',raw),('byte',packed)]:
        assert np.array_equal(read(source),old[name,'byte',CONFIG][:,1:,0])
    return raw,packed,keep,read


def counts(truth,current,last):
    changed = current!=truth
    result = []
    for j in range(2):
        a,b = truth[:,j],current[:,j]
        split = [np.sum(a*b<0),np.sum((a!=0)&(b==0)),np.sum((a==0)&(b!=0))]
        assert sum(split)==changed[:,j].sum()
        result.extend(split)
    wrong = changed.any(axis=1)
    result.append(wrong.sum())
    if last is None:
        result.extend(['-','-'])
    else:
        lost,restored = (wrong&~last).sum(),(last&~wrong).sum()
        assert last.sum()+lost-restored==wrong.sum()
        result.extend([lost,restored])
    return result,wrong


def report():
    raw,packed,keep,read = inputs()
    truth = read(raw)
    last = None
    def label(signs):
        return ''.join('LTH'[v+1] for v in signs[keep][0])
    print('continuous',label(truth))
    for b in DEPTHS:
        codes = [grid(x,b) for x in raw]
        if b==8:
            print('byte_mismatches',sum(np.count_nonzero(c/255!=p)
                                         for c,p in zip(codes,packed,strict=True)))
        current = read([x/((1<<b)-1) for x in codes])
        result,last = counts(truth,current,last)
        same = [int(np.array_equal(x[keep,:2],x[keep,2:])) for x in codes]
        print(b,4*(8+b),*result,label(current),*same)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
