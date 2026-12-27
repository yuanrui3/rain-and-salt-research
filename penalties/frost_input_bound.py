"""Bound the change of two drift rankings before replaying a rounded field."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import numpy as np
import frost_margin as m

d = m.depth
M = d.enc.M
COLS = (slice(3,4),slice(0,3))
BITS = (8,16)


def constants(net):
    a,b,c = [abs(net[name]) for name in ('w1','w2','w3')]
    path = 2*a[-1]@b@c
    factor = 1.5+path
    return np.array([.42+.16*factor[2],.14*np.linalg.norm(factor[:2])])


def independent(net):
    a,b,c = [abs(net[name]) for name in ('w1','w2','w3')]
    source = [F(float(v)) for v in a[-1]]
    first = [sum(v*F(float(w)) for v,w in zip(source,col,strict=True)) for col in b.T]
    with localcontext() as ctx:
        ctx.prec = 100
        factor = []
        for col in c.T:
            x = 2*sum(v*F(float(w)) for v,w in zip(first,col,strict=True))
            factor.append(D('1.5')+D(x.numerator)/D(x.denominator))
        return (D(.42)+D(.16)*factor[2],D(.14)*(factor[0]**2+factor[1]**2).sqrt())


def limits(gates,k,bits):
    # The same four coverage values are used in each of two arms.
    return gates.sum(axis=1)[:,None]*k[None,:]/(2**bits-1)


def freeze(fields,gates,net):
    signs = d.labels(fields)
    k,other = constants(net),independent(net)
    np.testing.assert_allclose(k,list(map(float,other)),rtol=1e-14,atol=0)
    gaps = np.column_stack([m.size(m.vector(fields[1][...,col]))-
                            m.size(m.vector(fields[0][...,col])) for col in COLS])
    frozen = {}
    for bits in BITS:
        bounds = limits(gates,k,bits)
        valid = m.certify(gaps,bounds)
        with localcontext() as ctx:
            ctx.prec = 100
            for i,g in enumerate(gates):
                total = sum(D(float(x)) for x in g)
                for j,v in enumerate(other):
                    check = total*v/(2**bits-1)
                    assert abs(check-D(float(bounds[i,j])))<=D('1e-14')*check
                    assert valid[i,j]==(check<abs(abs(D(float(gaps[i,j])))-D(m.EPS)))
        bounds.setflags(write=False)
        valid.setflags(write=False)
        frozen[bits] = bounds,valid
    return k,signs,frozen


def inputs():
    ref,states = M.get_inputs()
    rc = M.S.packed(ref)[...,0]
    assert np.array_equal(rc[:,:2],rc[:,2:])
    raw = []
    for name in d.enc.MODELS:
        q = states[name]
        t = np.clip(-q[...,0]/1.6,0.,1.)
        raw.append(.85*q[...,1]*t*t*(3-2*t))
    def render(values):
        return [M.render(x,rc,'neural')[0] for x in values]
    return raw,M.mask(rc),render


def audit(continuous,rounded,bounds,valid,labels):
    after = d.labels(rounded)
    joint = np.ones(len(labels),dtype=bool)
    for j,col in enumerate(COLS):
        fields = [x[...,col] for x in continuous+rounded]
        gap,new,old,changed,wide,_ = m.audit(fields)
        assert np.array_equal(old,labels[:,j]) and np.array_equal(changed,after[:,j])
        a,b,c,e = map(m.vector,fields)
        actual = m.size(a-c)+m.size(b-e)
        assert np.all(actual<=bounds[:,j]+1e-14)
        assert np.all(abs(new-gap)<=bounds[:,j]+1e-14)
        assert not np.any(valid[:,j]&~wide)
        joint &= wide
    assert not ((after!=labels)&valid).any()
    return joint


def report():
    raw,gates,render = inputs()
    continuous = render(raw)
    k,labels,frozen = freeze(continuous,gates,M.S.MODEL)
    print('constants',*(f'{x:.10f}' for x in k))
    strict = np.any(labels!=0,axis=1)
    active = np.any(gates>0,axis=1)
    assert not np.any(strict&~active)
    for bits in BITS:
        bounds,valid = frozen[bits]
        rounded = render([d.grid(x,bits)/(2**bits-1) for x in raw])
        field = audit(continuous,rounded,bounds,valid,labels)
        assert field.sum()=={8:64,16:140}[bits]
        both = valid.all(axis=1)
        for group,keep in [('all',np.ones(len(labels),dtype=bool)),('strict',strict),('active',active)]:
            print(bits,group,keep.sum(),*valid[keep].sum(axis=0),both[keep].sum(),
                  field[keep].sum(),(field&~both&keep).sum())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
