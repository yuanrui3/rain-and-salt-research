"""Fit one forecast fold. Never use excluded arrival pairs to set thresholds."""
import bisect
import heapq
import numpy as np


def thresholds(training, bits):
    intervals = np.sort(training, axis=1)
    cuts = []
    for a, b in intervals[np.argsort(intervals[:, 1])]:
        if a < b and (not cuts or cuts[-1] <= a):
            cuts.append(b)
    required = len(cuts)
    if required >= 2**bits:
        raise ValueError('infeasible threshold budget')
    while len(cuts) < 2**bits-1:
        bounds = np.array([0., *cuts, 1.])
        i = np.argmax(np.diff(bounds))
        cuts.insert(i, (bounds[i]+bounds[i+1])/2)
    return np.array(cuts), required


def independent(training, bits):
    # Discard all intervals containing the smallest remaining right endpoint.
    pending = [(min(x), max(x)) for x in training if min(x) < max(x)]
    wanted = []
    while pending:
        point = min(upper for _, upper in pending)
        wanted.append(point)
        pending = [(a,b) for a,b in pending if a >= point]
    required = len(wanted)
    gaps = [(a-b, a, b) for a,b in zip([0.]+wanted, wanted+[1.])]
    heapq.heapify(gaps)
    while len(wanted) < 2**bits-1:
        _, a, b = heapq.heappop(gaps)
        mid = (a+b)*.5
        bisect.insort(wanted, mid)
        heapq.heappush(gaps, (a-mid, a, mid))
        heapq.heappush(gaps, (mid-b, mid, b))
    return np.asarray(wanted), required


def encode(arrival, mode, bits, cuts):
    flags = np.zeros_like(arrival)
    if mode in ('ordered', 'full'):
        flags[:] = [1., -1.]
    if mode in ('full', 'exact'):
        return arrival, flags
    if mode == 'adaptive':
        idx = np.searchsorted(cuts, arrival, side='right')
        limits = np.r_[0., cuts, 1.]
        assert np.all(np.diff(cuts) > 0)
        assert ((limits[idx] <= arrival) & (arrival <= limits[idx+1])).all()
        value = (limits[idx]+limits[idx+1])*.5
        levels = 2**bits
    else:
        assert mode in ('ordered', 'uniform')
        levels = 2**(bits - int(mode == 'ordered'))
        idx = np.minimum((arrival*levels).astype(int), levels-1)
        value = (idx+.5)/levels
    assert ((idx >= 0) & (idx < levels)).all()
    return value, flags


def controls():
    # Touching intervals require different cuts. Include the right endpoint 1.
    z = np.array([[.5,0.], [.5,1.], [.25,.25]])
    for bits in (2,5,8):
        t, n = thresholds(z, bits)
        check, m = independent(z, bits)
        np.testing.assert_array_equal(t, check)
        assert n == m == 2
        values, _ = encode(z, 'adaptive', bits, t)
        assert values[1,1] == 1 and values[0,0] == values[1,0]
        assert values[0,1] < values[0,0] < values[1,1]
    try:
        thresholds(z, 1)
    except ValueError:
        return
    raise AssertionError('missing capacity check')


def polynomial(a):
    i, j = np.triu_indices(a.shape[1])
    return np.column_stack([a, a[:,i]*a[:,j], np.ones(len(a))])


def predict(x, y, held):
    mu, sd = x.mean(0), x.std(0)
    sd[sd < 1e-10] = 1.
    design = polynomial((x-mu)/sd)
    query = polynomial((held-mu)/sd)
    penalty = np.eye(design.shape[1])
    penalty[-1,-1] = 0.
    coef = np.linalg.solve(design.T @ design + penalty, design.T @ y)
    out = query @ coef
    a = np.vstack([design, penalty[:-1]])
    b = np.vstack([y, np.zeros((len(penalty)-1,2))])
    other = query @ np.linalg.lstsq(a, b, rcond=None)[0]
    np.testing.assert_allclose(out, other, atol=1e-8, rtol=0)
    return np.clip(out, 0., 1.)
