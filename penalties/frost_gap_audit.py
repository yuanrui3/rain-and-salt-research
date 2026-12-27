"""Separate drift arithmetic from material arithmetic without changing the interval."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import numpy as np
from test_frost_signed import shade
import frost_transfer as transfer

c = transfer.c
M = c.base.M


def binary_gap(fields):
    def arm(field):
        total = F(0)
        for row in zip(*(v.flat for v in field),strict=True):
            a,b,d,e = [F(float(x)) for x in row]
            total += ((d-e)-(a-b))**2
        q = total/16
        return (D(q.numerator)/D(q.denominator)).sqrt()
    return arm(fields[1])-arm(fields[0])


def decimal_gap(grid,gates,channel):
    net = M.S.MODEL
    weights = {i:[([D(float(w)) for w in row],D(float(b)))
                  for row,b in zip(net[f'w{i}'].T,net[f'b{i}'],strict=True)]
               for i in (1,2,3)}
    features = c.s.loc._features(M.S.UV,np.zeros(16),100)[:,:8]
    def arm(values):
        total = D(0)
        for site in features:
            uv = [D(float(z)) for z in site]
            outputs = [shade(uv,D(float(f)),D(float(g)),weights)[channel]
                       for f,g in zip(values,gates,strict=True)]
            total += sum(((v-w)-(x-y))**2 for x,y,v,w in zip(*outputs,strict=True))
        return (total/16).sqrt()
    return arm(grid[1])-arm(grid[0])


def replay():
    ref,states = M.get_inputs()
    rc = M.S.packed(ref)[...,0]
    gates = M.mask(rc)
    raw = [c.base.d.enc.frost(states[a],'continuous') for a in c.base.d.enc.MODELS]
    def render(values):
        return [M.render(x,rc,'neural')[0] for x in values]
    fields = render(raw)
    slopes = [c.point.tangent(x,gates,M.S.MODEL)[0] for x in raw]
    labels = c.base.d.labels(fields)
    _,result = transfer.freeze(raw,rc,fields,slopes,labels,13)
    grid,_,kinds,lo,hi,choices,agree,fail,*_ = result
    other,initial = c.s.freeze(raw,gates,fields,13)
    assert all(np.array_equal(a,b) for a,b in zip(grid,other,strict=True))
    actual = render(grid)
    observed = c.base.d.labels(actual)
    gap = c.point.gaps(actual)
    assert (observed!=labels).any(axis=1).sum()==42
    excess = np.maximum(0,np.maximum(lo-gap,gap-hi))
    print('outside',np.count_nonzero(excess),float(excess.max()))
    for i,j in np.argwhere(excess>0):
        lower = gap[i,j]<lo[i,j]
        side = 'lower' if lower else 'upper'
        x = D(float(gap[i,j]))
        endpoint = D(float((lo if lower else hi)[i,j]))
        direction = D(-1 if lower else 1)
        channel = c.s.COLS[j]
        force = []
        for f in raw:
            keys = np.stack((rc[i],c.base.d.grid(f[i],13)),axis=1)
            force.append(not transfer.prior.pattern(tuple(map(tuple,keys))))
        before = max(0.,initial[0][i,j]-gap[i,j],gap[i,j]-initial[1][i,j])
        print(('rough','normal')[j],side,'zero arms',sum(force),'shared',int(kinds[i]!=3))
        print('before',float(before),'tie distance',float(abs(abs(x)-D(1.e-9))))
        for digits in (60,100):
            with localcontext() as ctx:
                ctx.prec = digits
                stored = binary_gap([v[i,...,channel] for v in actual])
                real = decimal_gap([v[i] for v in grid],gates[i],channel)
                print(digits,'measured stored real',*(f'{direction*(v-endpoint):.12E}'
                      for v in (x,stored,real)))
                print(digits,'gap arithmetic shader difference',f'{x-stored:.12E}',f'{stored-real:.12E}')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    replay()
