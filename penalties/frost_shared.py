"""Recognize the same signed sum or its negative across two fitted arms."""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations
import numpy as np
import frost_cancel as c

NAMES = ('empty','equal','opposite','neither')


def pattern(keys):
    a,b,c0,d = keys
    count = Counter((b,c0))
    count.subtract((a,d))
    return {k:n for k,n in count.items() if n}


def classify(left,right):
    x,y = pattern(left),pattern(right)
    return (0 if not x else 1) if x==y else 2 if x=={k:-n for k,n in y.items()} else 3


def permute(left,right):
    a,b,d,e = left
    u,v,w,z = right
    same = (b,d,u,z) in permutations((a,e,v,w))
    reverse = (b,d,v,w) in permutations((a,e,u,z))
    return 0 if same and reverse else 1 if same else 2 if reverse else 3


def exact(a,b,kind):
    def field(cells):
        for vals in zip(*(cell.flat for cell in cells),strict=True):
            x,y,z,t = (F(float(v)) for v in vals)
            yield (z-t)-(x-y)
    for x,y in zip(field(a),field(b),strict=True):
        if kind==0:
            assert x==y==0
        elif kind==1:
            assert x==y
        else:
            assert kind==2 and x== -y


def prepare(raw,rc,fields,slopes,labels,bits):
    grid,_,point_bad,_,pair = c.plan(raw,rc,fields,slopes,labels,bits)
    keys = [np.stack((rc,c.base.d.grid(x,bits)),axis=2) for x in raw]
    kinds = []
    for x,y in zip(*keys,strict=True):
        a,b = tuple(map(tuple,x)),tuple(map(tuple,y))
        k = classify(a,b)
        assert k==permute(a,b)
        kinds.append(k)
    kinds = np.asarray(kinds)
    match = kinds!=3
    low,high,_,old_a,old_f = pair[1]
    lo,hi = [np.where(match[:,None],0,x) for x in (low,high)]
    choices = c.s.possible(lo,hi)
    contains = np.take_along_axis(choices,(labels+1)[...,None],axis=2)[...,0]
    agree = (contains&(choices.sum(axis=2)==1)).all(axis=1)
    fail = (~contains).any(axis=1)
    for item in (lo,hi,choices,agree,fail,kinds):
        item.setflags(write=False)
    return grid,point_bad,kinds,lo,hi,choices,agree,fail,old_a,old_f


def report():
    ref,states = c.base.M.get_inputs()
    rc = c.base.M.S.packed(ref)[...,0]
    raw = [c.base.d.enc.frost(states[a],'continuous') for a in c.base.d.enc.MODELS]
    def render(x):
        return [c.base.M.render(v,rc,'neural')[0] for v in x]
    fields = render(raw)
    labels = c.base.d.labels(fields)
    slopes = [c.point.tangent(x,c.base.M.mask(rc),c.base.M.S.MODEL)[0] for x in raw]
    frozen = {b:prepare(raw,rc,fields,slopes,labels,b) for b in c.base.BITS}
    subset = ~(frozen[8][-2]|frozen[8][-1])
    assert subset.sum()==24
    for b,(grid,point_bad,kinds,lo,hi,possible,agree,fail,old_a,old_f) in frozen.items():
        measured = render(grid)
        actual = c.base.d.labels(measured)
        bad = (actual!=labels).any(axis=1)
        gap = c.point.gaps(measured)
        for j in np.flatnonzero(kinds!=3):
            exact(measured[0][j],measured[1][j],kinds[j])
        excess = np.maximum(0,np.maximum(lo-gap,gap-hi))
        rejected = ~np.take_along_axis(possible,(actual+1)[...,None],axis=2)[...,0]
        wrong = (agree&bad)|(fail&~bad)
        lost = (old_a|old_f)&~(agree|fail)
        switched = (agree&old_f)|(fail&old_a)
        errors = point_bad!=bad
        assert errors.sum()==(24 if b==8 else 0)
        print('audit',b,np.count_nonzero(gap[kinds!=3]),np.count_nonzero(excess),
              float(excess.max()),rejected.sum(),wrong.sum(),lost.sum(),switched.sum())
        for name,k in [('all',np.ones(len(rc),dtype=bool)),('subset',subset)]:
            print(b,name,*np.bincount(kinds[k],minlength=4),(agree&k).sum(),(fail&k).sum(),
                  (k&~agree&~fail).sum(),(errors&k&(agree|fail)&~wrong).sum() if b==8 else '-')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
