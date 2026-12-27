"""Use exact equality of fixed material inputs before testing drift intervals."""
from collections import Counter
import numpy as np
import frost_point as point
import rounding_codes as codes

s = point.s
base = s.base
RULES = ('history','multiset')


def matches(keys):
    a,b,c,d = keys
    repeated = a==c and b==d
    either = Counter((b,c))==Counter((a,d))
    assert either==(repeated or (a==b and c==d))
    return repeated,either


def decision(arms,labels,mask):
    lower,higher = [tuple(np.where(zero[:,None],0,x) for x in bounds)
                    for bounds,zero in zip(arms,mask,strict=True)]
    lo,hi = s.sub(higher,lower)
    choices = s.possible(lo,hi)
    contains = np.take_along_axis(choices,(labels+1)[...,None],axis=2)[...,0]
    agree = (contains&(choices.sum(axis=2)==1)).all(axis=1)
    fail = (~contains).any(axis=1)
    return lo,hi,choices,agree,fail


def plan(raw,rc,continuous,slopes,labels,bits):
    gates = base.M.mask(rc)
    grid,prior = s.freeze(raw,gates,continuous,bits)
    arms = [s.predict_arm(x,y,gates,v) for x,y,v in zip(raw,grid,continuous,strict=True)]
    approximate = [v+t*(y-x)[:,:,None,None]
                   for v,t,x,y in zip(continuous,slopes,raw,grid,strict=True)]
    point_bad = (base.d.labels(approximate)!=labels).any(axis=1)
    empty = np.zeros((2,len(rc)),dtype=bool)
    assert all(np.array_equal(x,y) for x,y in zip(decision(arms,labels,empty),prior[:5],strict=True))
    detections = []
    for x,y in zip(raw,grid,strict=True):
        inputs = base.d.grid(x,bits)
        assert np.array_equal(inputs/(2**bits-1),y)
        keys = np.stack((rc,inputs),axis=2)
        detections.append([matches(tuple(map(tuple,row))) for row in keys])
    masks = np.array(detections).transpose(2,0,1)
    decisions = [decision(arms,labels,mask) for mask in masks]
    for row in decisions:
        for x in row:
            x.setflags(write=False)
    return grid,prior,point_bad,masks,decisions


def replay():
    ref,states = base.M.get_inputs()
    rc = base.M.S.packed(ref)[...,0]
    raw = [base.d.enc.frost(states[a],'continuous') for a in base.d.enc.MODELS]
    def render(values):
        return [base.M.render(x,rc,'neural')[0] for x in values]
    continuous = render(raw)
    labels = base.d.labels(continuous)
    slopes = [point.tangent(x,base.M.mask(rc),base.M.S.MODEL)[0] for x in raw]
    frozen = {b:plan(raw,rc,continuous,slopes,labels,b) for b in base.BITS}
    unknown = ~(frozen[8][1][3]|frozen[8][1][4])
    assert unknown.sum()==71
    errors = None
    for bits,(grid,prior,point_bad,masks,decisions) in frozen.items():
        measured = render(grid)
        observed = base.d.labels(measured)
        gap = point.gaps(measured)
        changed = (observed!=labels).any(axis=1)
        assert changed.sum()=={8:84,16:9}[bits]
        if bits==8:
            errors = point_bad!=changed
            assert errors.sum()==24 and not (errors&~unknown).any()
        # The weaker rule must be a subset in each arm.
        assert not (masks[0]&~masks[1]).any()
        print('extra',bits,*np.sum(masks[1]&~masks[0],axis=1))
        for name,mask,result in zip(RULES,masks,decisions,strict=True):
            lo,hi,choices,agree,fail = result
            for field,forced in zip(measured,mask,strict=True):
                assert all(codes.exact(sample) for sample in field[forced])
            excess = np.maximum(0,np.maximum(lo-gap,gap-hi))
            excluded = ~np.take_along_axis(choices,(observed+1)[...,None],axis=2)[...,0]
            wrong = (agree&changed)|(fail&~changed)
            print('audit',bits,name,np.count_nonzero(excess),float(excess.max()),
                  excluded.sum(),wrong.sum())
            lost = (prior[3]|prior[4])&~(agree|fail)
            reversed_sign = (agree&prior[4])|(fail&prior[3])
            for group,k in (('all',np.ones(len(rc),dtype=bool)),('subset',unknown)):
                count = int((errors&k&(agree|fail)&~wrong).sum()) if bits==8 else '-'
                print(bits,name,group,*mask[:,k].sum(axis=1),(agree&k).sum(),
                      (fail&k).sum(),(k&~agree&~fail).sum(),(lost&k).sum(),
                      (reversed_sign&k).sum(),count)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    replay()
