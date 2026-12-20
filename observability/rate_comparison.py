"""Missing reference comparison with a response rate limit at every fixed site."""
from collections import Counter
from pathlib import Path
import numpy as np

from rate_site import site
import trace_sensitivity as t


def verify_previous(actual, expected):
    for x,y in zip(actual.splitlines(), expected.splitlines(), strict=True):
        if x.startswith('loss ') and not x.startswith('loss step '):
            u,v = x.split(),y.split()
            assert u[:4] == v[:4] and u[11:] == v[11:]
            t.same(np.array(u[4:11],float),np.array(v[4:11],float))
        else:
            assert x == y


def budget(start, moves):
    curves, indices = [], []
    for d, row in zip((-1,1), moves, strict=True):
        assert np.min(d*row) >= -t.EPS
        order, gain = t.order(d*row/len(row))
        indices.append(order)
        curves.append(start+d*gain)
    toward = curves[0] if start > 0 else curves[1]
    first = 0 if t.sign(start) == 0 else next(
        (j for j,x in enumerate(toward) if t.sign(x) != t.sign(start)),None)
    status = 'unavailable' if first is None else 'tie' if not t.sign(toward[first]) else 'cross'
    return np.array(curves), indices, first, status


def decision(start, outer, inner):
    if not t.sign(start):
        return 'tie'
    i = 0 if start>0 else 1
    if t.sign(outer[i,1]) == t.sign(start):
        return 'certified'
    if not t.sign(inner[i,1]):
        return 'tie'
    if t.sign(inner[i,1]) != t.sign(start):
        return 'reversal'
    return 'unresolved'


def measure(ref,a,b,z):
    # Input layout is site, night, four branches, channel components.
    la,lb,old,_ = t.envelope(ref,a,b,z,True)
    start = la-lb
    n,nights,_,dim = ref.shape
    phases = len(z)
    assert n % phases == 0 and z.shape == (phases,nights,4)
    coeff = -2*(t.contrast(a)-t.contrast(b))[:,:,None,:]*t.SIGNS[None,None,:,None]/nights
    bounds = np.empty((2,n))
    attained = np.empty_like(bounds)
    paths = np.empty((2,)+ref.shape)
    for j in range(n):
        f = z[j//(n//phases)].ravel()
        x,y,w = site(f,coeff[j].reshape(-1,dim),ref[j].reshape(-1,dim),old[:,j])
        bounds[:,j],attained[:,j] = x,y
        paths[:,j] = w.reshape(2,nights,4,dim)
    prev = budget(start,old)[0]
    outer,_,lower,lkind = budget(start,bounds)
    inner,ids,upper,ukind = budget(start,attained)
    for wide,narrow in ((prev,outer),(outer,inner)):
        assert (wide[0] <= narrow[0]+t.EPS).all() and (wide[1] >= narrow[1]-t.EPS).all()
    if upper is not None:
        assert lower is not None and lower <= upper
    if dim == 1:
        t.same(outer,inner)
        assert (lower,lkind) == (upper,ukind)
    # Directly evaluate all witnesses and the selected subsets. No use of the
    # linearized coefficient formula in these squared losses.
    baseline = t.direct(a,ref)-t.direct(b,ref)
    t.same(baseline.mean(),start)
    checks = {0,1,n}
    for k in (lower,upper):
        if k:
            checks.update((k-1,k))
    for j,order in enumerate(ids):
        completed = t.direct(a,paths[j])-t.direct(b,paths[j])
        t.same(completed-baseline,attained[j])
        t.same(start+np.r_[0.,np.cumsum((completed-baseline)[order])/n],inner[j])
        for k in checks:
            q = ref.copy()
            q[order[:k]] = paths[j,order[:k]]
            gap = (t.direct(a,q)-t.direct(b,q)).mean()
            t.same(gap,inner[j,k])
            assert t.sign(gap) == t.sign(inner[j,k])
    label = decision(start,outer,inner)
    return start,outer,inner,lower,lkind,upper,ukind,label


def run():
    verify_previous(t.run(),Path(__file__).with_name('traces.txt').read_text())
    import transfer as original
    states = original.base.inputs()
    table = original.base.trial.fit(*original.base.trial.training())
    rows = ['step channel bound baseline one_low one_high first crossing before at decision']
    counts = Counter()
    for step in (2,10):
        y = states[step]
        z = np.stack([y[j::4].reshape(128,4) for j in range(4)])
        raw = (original.study.material(y,'reference'), original.study.material(y,'neural'),
               original.base.trial.table_surface(y,original.study.IDS,table))
        packed = list(map(t.pack,raw))
        for label,cols in [('normal',slice(3)),('roughness',slice(3,4))]:
            ref,a,b = (arr[...,cols] for arr in packed)
            start,outer,inner,lo,lkind,hi,hkind,status = measure(ref,a,b,z)
            counts[status] += 1
            cases = [('exact',inner,hi,hkind)] if label=='roughness' else [
                ('outer',outer,lo,lkind),('witness',inner,hi,hkind)]
            for kind,curves,k,cross in cases:
                toward = curves[0] if start>0 else curves[1]
                values = [f'{v:.14e}' for v in (start,*curves[:,1])]
                before = f'{toward[k-1]:.14e}' if k else '-'
                at = f'{toward[k]:.14e}' if k is not None else '-'
                count = str(k) if k is not None else '-'
                rows.append(' '.join([str(step),label,kind,*values,count,cross,before,at,status]))
    rows.append('one_trace certified tie reversal unresolved')
    rows.append('counts '+' '.join(str(counts[k]) for k in ('certified','tie','reversal','unresolved')))
    return '\n'.join(rows)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(run())
