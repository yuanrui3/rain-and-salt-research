"""Check joint resolution at the seven intermediate precision choices."""
from itertools import product
from unittest.mock import patch
import numpy as np
import frost_shared as prior

c = prior.c


def enumerate_choices(labels,options):
    values = [tuple(i-1 for i,p in enumerate(row) if p) for row in options]
    joint = {tuple(labels)==pair for pair in product(*values)}
    assert joint
    return joint=={True},joint=={False},len(joint)==1 and any(len(v)>1 for v in values)


def freeze(raw,rc,fields,slopes,labels,b):
    original = c.s.freeze
    with patch.object(c.s,'freeze') as capture:
        calls = []
        def record(*args):
            result = original(*args)
            calls.append(result[1][3:5])
            return result
        capture.side_effect = record
        final = prior.prepare(raw,rc,fields,slopes,labels,b)
    (initial,) = calls
    return initial,final


def report():
    ref,states = c.base.M.get_inputs()
    rc = c.base.M.S.packed(ref)[...,0]
    raw = [c.base.d.enc.frost(states[a],'continuous') for a in c.base.d.enc.MODELS]
    def render(x):
        return [c.base.M.render(v,rc,'neural')[0] for v in x]
    fields = render(raw)
    labels = c.base.d.labels(fields)
    slopes = [c.point.tangent(x,c.base.M.mask(rc),c.base.M.S.MODEL)[0] for x in raw]
    frozen = {b:freeze(raw,rc,fields,slopes,labels,b) for b in range(9,16)}
    unresolved,errors = [],[]
    for b,(first,result) in frozen.items():
        grid,_,kinds,lo,hi,choices,agree,fail,old_a,old_f = result
        measured = render(grid)
        actual = c.base.d.labels(measured)
        bad = (actual!=labels).any(axis=1)
        assert bad.sum()==[71,74,55,54,42,29,18][b-9]
        gap = c.point.gaps(measured)
        for j in np.flatnonzero(kinds!=3):
            prior.exact(measured[0][j],measured[1][j],kinds[j])
        for field,x in zip(measured,grid,strict=True):
            codes = np.stack((rc,x),axis=2)
            for row,sample in zip(codes,field,strict=True):
                if not prior.pattern(tuple(map(tuple,row))):
                    assert c.codes.exact(sample)
        a,f,ambiguous = np.array([enumerate_choices(*row) for row in
                                  zip(labels,choices,strict=True)]).T
        assert np.array_equal(a,agree) and np.array_equal(f,fail)
        unknown = ~(agree|fail)
        lost = (old_a|old_f|first[0]|first[1])&unknown
        reverse = (agree&(old_f|first[1]))|(fail&(old_a|first[0]))
        rejected = ~np.take_along_axis(choices,(actual+1)[...,None],axis=2)[...,0]
        excess = np.maximum(0,np.maximum(lo-gap,gap-hi))
        wrong = (agree&bad)|(fail&~bad)
        unresolved.append(unknown)
        errors.append(wrong)
        print('audit',b,np.count_nonzero(excess),float(excess.max()),rejected.sum(),
              lost.sum(),reverse.sum(),wrong.sum())
        print(b,(~(first[0]|first[1])).sum(),(~(old_a|old_f)).sum(),unknown.sum(),
              agree.sum(),fail.sum(),bad.sum(),(unknown&bad).sum(),(unknown&~bad).sum(),
              ambiguous.sum())
    print('total',np.sum(unresolved),np.any(unresolved,axis=0).sum(),np.any(errors,axis=0).sum())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
