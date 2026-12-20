"""Check the published outer bounds by grouping branches before sites.

Use phase-wise arrays in the original night order, prefix sums from low frost
and independent integration of the affine speed limits. No path construction
or witness claims are made here.
"""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parent
EPS = 1e-12


def interval(z,r,a,b):
    # Axes are night, weather, action, site, component.
    def response(v):
        return v[:,0,1]+v[:,1,0]-v[:,0,0]-v[:,1,1]
    def norm2(v):
        return np.square(v).sum(axis=-1).mean(axis=0)
    p,q,y = map(response,(a,b,r))
    fixed = norm2(p)-norm2(q)
    actual = norm2(p-y)-norm2(q-y)
    derivative = 2*(p-q)/len(p)
    by_state = {}
    for i,night in enumerate(z):
        for order in range(2):
            for action in range(2):
                state = float(night[order,action])
                sign = 1 if action == order else -1
                by_state[state] = by_state.get(state,0.) + sign*derivative[i]
    levels = np.array(sorted(by_state))
    weights = np.stack([by_state[key] for key in levels])
    # The total is identically zero because each quartet has two of each sign.
    assert np.max(abs(weights.sum(axis=0))) < EPS
    widths = np.diff(levels)[:,None]
    mid = (levels[1:]+levels[:-1])[:,None]/2
    prefix = np.cumsum(weights,axis=0)[:-1]
    if r.shape[-1]==1:
        speed = .16*(.90+.68*1.8*mid)
        center = fixed+.42*(levels[:,None]*weights[...,0]).sum(axis=0)
        radius = (widths*speed*abs(prefix[...,0])).sum(axis=0)
        lower,upper = center-radius,center+radius
    else:
        speed = .14*1.2*(1.38+.73*3.6*2/np.sqrt(27)*mid)
        radius = (widths*speed*np.sqrt((prefix**2).sum(axis=-1))).sum(axis=0)
        tangent = np.hypot(weights[:,:,0],weights[:,:,1])
        full = np.hypot(tangent,weights[:,:,2])
        up = np.where(weights[:,:,2]>=0,full,tangent).sum(axis=0)
        down = np.where(weights[:,:,2]<=0,full,tangent).sum(axis=0)
        lower,upper = fixed-np.minimum(radius,down),fixed+np.minimum(radius,up)
    assert (lower<=actual+EPS).all() and (upper>=actual-EPS).all()
    return np.stack((actual,lower,upper))


def audit():
    sys.path.insert(0,str(ROOT.parent/'sensitivity'))
    import transfer as m
    table = m.base.trial.fit(*m.base.trial.training())
    states = m.base.inputs()
    report = (ROOT/'rates.txt').read_text().splitlines()
    for seconds in (2,10):
        z = states[seconds]
        data = [m.study.material(z,'reference'),m.study.material(z,'neural'),
                m.base.trial.table_surface(z,m.study.IDS,table)]
        for key,cols in [('normal',slice(3)),('roughness',slice(3,4))]:
            cases = [interval(z[f::4],*(v[f::4,...,cols] for v in data)) for f in range(4)]
            actual,lo,hi = np.hstack(cases)
            assert len(actual)==256
            baseline = actual.mean()
            numbers = [baseline,baseline+min(0,min(lo-actual))/256,
                       baseline+max(0,max(hi-actual))/256]
            kind = 'exact' if key=='roughness' else 'outer'
            fields, = [s.split() for s in report if s.split()[:3]==[str(seconds),key,kind]]
            np.testing.assert_allclose(numbers,list(map(float,fields[3:6])),atol=EPS,rtol=0)
            assert baseline>EPS
            # Minimize the raw sum at every deletion budget via a recurrence.
            costs = np.zeros(257)
            for known,missing in zip(actual,lo,strict=True):
                remain = costs+known
                remain[1:] = np.minimum(remain[1:],costs[:-1]+missing)
                costs = remain
            hits = np.flatnonzero(costs/256<=EPS)
            if not hits.size:
                assert fields[6]=='-'
            else:
                k = hits[0]
                assert k==int(fields[6])
                np.testing.assert_allclose(costs[k-1:k+1]/256,list(map(float,fields[8:10])),
                                           atol=EPS,rtol=0)
    print('PASS phase-wise prefix bounds and first outer crossings')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit()
