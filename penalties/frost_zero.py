"""Compare exact simplifications of input keys on the same fixed neural material."""
import numpy as np
import frost_shared as prior

c = prior.c
s = c.s
M = s.base.M
RULES = ('raw','gate','zero','both')


def key(rule,coverage,code,gate):
    if rule in ('zero','both') and (gate==0 or code==0):
        return ('base',)
    return (gate if rule in ('gate','both') else coverage,code)


def classify(rule,rc,gates,codes):
    tables = []
    for inputs in codes:
        tables.append([tuple(key(rule,*cell) for cell in zip(*row,strict=True))
                       for row in zip(rc,inputs,gates,strict=True)])
    zero = np.array([[not prior.pattern(k) for k in table] for table in tables])
    kind = np.array([prior.classify(*pair) for pair in zip(*tables,strict=True)])
    return zero,kind


def freeze(raw,rc,fields,labels,b):
    gates = M.mask(rc)
    codes = [s.base.d.grid(x,b) for x in raw]
    grid = [x/(2**b-1) for x in codes]
    arms = [s.predict_arm(x,y,gates,f) for x,y,f in zip(raw,grid,fields,strict=True)]
    rows = {}
    for rule in RULES:
        zero,kind = classify(rule,rc,gates,codes)
        lo,hi = c.decision(arms,labels,zero)[:2]
        lo,hi = [np.where((kind!=3)[:,None],0,x) for x in (lo,hi)]
        options = s.possible(lo,hi)
        hit = np.take_along_axis(options,(labels+1)[...,None],axis=2)[...,0]
        a = (hit&(options.sum(axis=2)==1)).all(axis=1)
        f = (~hit).any(axis=1)
        rows[rule] = zero,kind,lo,hi,options,a,f
    return grid,rows


def report():
    ref,states = M.get_inputs()
    rc = M.S.packed(ref)[...,0]
    raw = [s.base.d.enc.frost(states[a],'continuous') for a in s.base.d.enc.MODELS]
    def render(x):
        return [M.render(y,rc,'neural')[0] for y in x]
    fields = render(raw)
    labels = s.base.d.labels(fields)
    frozen = {b:freeze(raw,rc,fields,labels,b) for b in range(8,17)}
    for b,(grid,rows) in frozen.items():
        actual = render(grid)
        truth = s.base.d.labels(actual)
        bad = (truth!=labels).any(axis=1)
        gap = c.point.gaps(actual)
        z0,k0,l0,h0,*_ = rows['raw']
        outside = (gap<l0)|(gap>h0)
        assert outside.sum()==int(b==13)
        if b==13:
            i,j = np.argwhere(outside)[0]
            print('miss',j,*[int(c.codes.exact(x[i])) for x in actual],
                  *(rows[rule][0][:,i].sum() for rule in RULES))
        for rule,(z,k,l,h,opt,a,f) in rows.items():
            for x,mask in zip(actual,z,strict=True):
                assert all(c.codes.exact(v) for v in x[mask])
            for i in np.flatnonzero(k!=3):
                prior.exact(actual[0][i],actual[1][i],k[i])
            assert not (z0&~z).any()
            changed = np.any((l!=l0)|(h!=h0),axis=1)
            excluded = ~np.take_along_axis(opt,(truth+1)[...,None],axis=2)[...,0]
            print(b,rule,(z&~z0).sum(),(k==1).sum(),(k==2).sum(),
                  ((k==3)&(k0!=3)).sum(),((k!=3)&(k0==3)).sum(),changed.sum(),
                  ((gap<l)|(gap>h)).sum(),excluded.sum(),((a&bad)|(f&~bad)).sum(),(~a&~f).sum())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
