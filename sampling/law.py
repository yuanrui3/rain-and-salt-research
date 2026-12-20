"""Finite light assignments, ties and log10 upper bounds."""
import math
import numpy as np

EPS = 1e-10


def reduce_nights(d, count):
    assert d.shape[0] == 512
    if count == 512:
        return d
    if count == 1:
        return d.mean(axis=0, keepdims=True)
    assert count == 4
    fold = (np.arange(512)//4) % 4
    return np.stack([d[fold == j].mean(axis=0) for j in range(4)])


def log_bound(x):
    """Input has already been oriented toward the full-average winner."""
    if x.min(axis=1).mean() > EPS:
        return -math.inf, None
    scale = np.max(abs(x))
    z = x / scale
    shift = z.min(axis=1)
    centered = z - shift[:, None]
    offset = len(z) * (EPS / scale) - shift.sum()
    best = (0., 0.)
    for k in range(-80, 65):
        t = 2.**(k/4)
        value = t*offset + np.log(np.exp(-t*centered).mean(axis=1)).sum()
        best = min(best, (float(value), t))
    return best[0] / math.log(10), best[1]


def enumerate_means(x):
    assert len(x) in (1, 4)
    sums = np.array([0.])
    for row in x:
        sums = np.add.outer(sums, row).ravel()
    return sums / len(x)


def statistics(d):
    assert d.ndim == 2 and np.isfinite(d).all()
    gap = float(d.mean())
    sd = math.sqrt(d.var(axis=1).sum()) / len(d)
    if abs(gap) <= EPS:
        return gap, sd, None
    oriented = d * np.sign(gap)
    logp, t = log_bound(oriented)
    mask, reverse = None, None
    if len(d) in (1, 4):
        scores = enumerate_means(oriented)
        mask = scores <= EPS
        reverse = int(np.count_nonzero(scores < -EPS))
        assert abs(scores.mean() - abs(gap)) <= EPS
        assert abs(scores.var() - sd**2) <= EPS
        if mask.any():
            assert math.log10(mask.mean()) <= logp + 1e-8
    return gap, sd, (logp, t, mask, reverse)


def log_union(logs):
    top = max(logs)
    if top == -math.inf:
        return top
    return min(0., top + math.log10(math.fsum(10.**(p-top) for p in logs)))


def family_counts(by_group):
    # Same enumeration order within each group. Different groups draw independently.
    total = success = 1
    for masks in by_group:
        any_fail = np.logical_or.reduce(masks)
        total *= any_fail.size
        success *= any_fail.size - int(any_fail.sum())
    return total-success, total
