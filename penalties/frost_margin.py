"""Sufficient margins for preserving the sign of a drift comparison."""
from decimal import Decimal as D,localcontext
import numpy as np
import frost_depth as depth

EPS = 1e-9


def vector(cells):
    return (cells[:,2]-cells[:,3])-(cells[:,0]-cells[:,1])


def size(field):
    return np.sqrt(np.sum(field*field,axis=2).mean(axis=1))


def certify(gap,limit):
    return limit < abs(abs(gap)-EPS)


def scalar(sample):
    def history(x):
        return [(c-a)-(d-b) for a,b,c,d in zip(
            *[[D(float(v)) for v in cell.flat] for cell in x],strict=True)]
    def norm(x):
        return (sum(v*v for v in x)/16).sqrt()
    a,b,c,d = map(history,sample)
    low,high,u,v = map(norm,(a,b,c,d))
    gap,new = high-low,v-u
    mag = abs(low-u)+abs(high-v)
    field = norm([x-y for x,y in zip(a,c,strict=True)])+norm([x-y for x,y in zip(b,d,strict=True)])
    tol = D(EPS)
    def label(x):
        return int(x>tol)-int(x< -tol)
    margin = abs(abs(gap)-tol)
    assert abs(new-gap)<=mag+D('1e-54') and mag<=field+D('1e-54')
    return (label(gap),label(new),field<margin,mag<margin), (gap,new,field,mag)


def audit(fields):
    a,b,c,d = map(vector,fields)
    low,high,u,v = map(size,(a,b,c,d))
    gap,new = high-low,v-u
    mag = abs(low-u)+abs(high-v)
    field = size(a-c)+size(b-d)
    assert np.all(abs(new-gap)<=mag+1.e-15) and np.all(mag<=field+1.e-15)
    old_label = depth.s.direction(high,low)
    new_label = depth.s.direction(v,u)
    wide,tight = certify(gap,field),certify(gap,mag)
    assert not (wide&~tight).any() and not (tight&(old_label!=new_label)).any()
    with localcontext() as ctx:
        ctx.prec = 160
        for i,sample in enumerate(zip(*fields,strict=True)):
            checks,values = scalar(sample)
            assert checks==(old_label[i],new_label[i],wide[i],tight[i])
            assert max(abs(float(x)-y[i]) for x,y in zip(values,(gap,new,field,mag),strict=True))<1.e-14
    return gap,new,old_label,new_label,wide,tight


def report():
    raw,_,_,read = depth.inputs()
    def render(x):
        # The original closure returns labels. Capture the fields before reduction.
        fields = []
        original = depth.labels
        def save(values):
            fields.extend(values)
            return original(values)
        with depth.patch.object(depth,'labels',save):
            signs = read(x)
        assert len(fields)==2
        return fields,signs
    continuous,original = render(raw)
    for bits in (8,16):
        rounded,observed = render([depth.grid(x,bits)/(2**bits-1) for x in raw])
        joint = np.ones((164,3),dtype=bool)
        for j,(name,col) in enumerate((('rough',slice(3,4)),('normal',slice(0,3)))):
            gap,new,before,after,wide,tight = audit([x[...,col] for x in continuous+rounded])
            assert np.array_equal(before,original[:,j]) and np.array_equal(after,observed[:,j])
            bad = before!=after
            flip = before*after<0
            joint &= np.column_stack((~bad,wide,tight))
            def maximum(x,mask):
                return f'{max(abs(x[mask]))*1e6:.9f}' if mask.any() else 'NA'
            print(bits,name,(~bad).sum(),wide.sum(),tight.sum(),
                  maximum(new-gap,bad),maximum(gap,bad),maximum(gap,flip))
        print(bits,'both',*joint.sum(axis=0))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
