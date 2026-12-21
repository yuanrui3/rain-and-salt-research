"""All feasible final-loss outcomes under independent rounding of two heights."""
from itertools import product

from witness import loss


def quantize(x, q):
    assert type(q) is int and q > 0 and type(x) is int
    return q*((2*x+q)//(2*q))


def interval(y, q):
    assert type(y) is int and type(q) is int and q > 0 and y % q == 0
    return y-q//2, y+(q-1)//2


def observe(history, q):
    return tuple((quantize(x, q), quantize(y, q)) for x, y in history)


def effect(history):
    return loss([x-y for x, y in history])


def choices(hit, miss, q, baseline):
    # Store one exact pair for each possible resolution flag.
    a, b = interval(hit, q)
    c, d = interval(miss, q)
    lo, hi = a-d, b-c
    if baseline:
        assert lo <= 0 <= hi
        lo = hi = 0
    out = {}
    nearest = min(hi, max(lo, 0))
    if abs(nearest) <= 10:
        out[False] = nearest
    if hi > 10:
        out[True] = max(11, lo)
    elif lo < -10:
        out[True] = min(-11, hi)
    # Choose a miss value in [c,d] intersected with [a-delta,b-delta].
    for flag, delta in out.items():
        left, right = max(c, a-delta), min(d, b-delta)
        assert left <= right
        y = min(right, max(left, miss))
        assert c <= y <= d and a <= y+delta <= b
        out[flag] = (y+delta, y)
    assert out
    return out


def possible(readings, q):
    end = len(readings)-1
    assert 4 <= end <= 12
    opts = [choices(h, m, q, t < 2) for t, (h, m) in enumerate(readings)]
    # A forced resolved sample rules out every earlier candidate for last.
    forced = max((t for t, flags in enumerate(opts) if False not in flags), default=-1)
    candidates = {}
    if forced < 0:
        candidates[('never',)] = -1
    for t in range(max(2, forced), end+1):
        if True in opts[t]:
            key = ('bracket', t, t+1, end-t-1) if t <= end-3 else ('censored', end)
            candidates[key] = t
    witnesses = {}
    for key, last in sorted(candidates.items()):
        history = tuple(row[t == last or False not in row] for t, row in enumerate(opts))
        assert all(h == m for h, m in history[:2])
        assert observe(history, q) == readings and effect(history) == key
        witnesses[key] = history
    assert witnesses
    return witnesses


def enumerate_levels(readings, q):
    # Independent reference. Use a remainder test, not the analytic preimage.
    def maps_to(x, y):
        k, r = divmod(x, q)
        return (k+int(r >= q-r))*q == y

    options = []
    for t, (h, m) in enumerate(readings):
        flags = {}
        for x in range(h-q, h+q+1):
            for y in range(m-q, m+q+1):
                if t < 2 and x != y:
                    continue
                if maps_to(x, h) and maps_to(y, m):
                    delta = x-y
                    flags[delta < -10 or delta > 10] = delta
        assert flags
        options.append(tuple(flags.values()))
    return {loss(seq) for seq in product(*options)}
