"""Object-frame angular errors on complete tracks, including gaps and returns."""
from collections import Counter
import numpy as np
import turn

MODES = ('Attached', 'Smooth', 'Sliding', 'Flip')
KINDS = ('adjacent', 'gap', 'repeat', 'reference')


def tracks(frames, n, period):
    """Frame rows are canonical IDs in increasing order. No implicit remapping."""
    if (type(n) is not int or type(period) is not int or
            min(n, period, len(frames)) <= 0 or period > len(frames)):
        raise ValueError('invalid mask dimensions or period')
    seen = np.zeros((len(frames), n), dtype=bool)
    for t, ids in enumerate(frames):
        ids = np.asarray(ids)
        if ids.ndim != 1 or (ids.size and (ids.dtype.kind not in 'iu'
                or ids[0] < 0 or ids[-1] >= n or np.any(ids[1:] <= ids[:-1]))):
            raise ValueError('invalid or unsorted IDs')
        if ids.size:
            seen[t, ids] = True
    if not np.array_equal(seen[period:], seen[:-period]):
        raise ValueError('repeated pose has a different mask')
    arrivals = seen[1:] & ~seen[:-1]
    departures = ~seen[1:] & seen[:-1]
    runs = np.cumsum(np.vstack((seen[:1], arrivals)), axis=0)
    flipped = seen & (runs % 2 == 0)
    i, t = np.nonzero(seen.T)
    same = i[1:] == i[:-1]
    dt = np.diff(t)
    pairs = {}
    for key, keep in [('adjacent', same & (dt == 1)), ('gap', same & (dt > 1))]:
        pairs[key] = np.column_stack((i[1:][keep], t[:-1][keep], t[1:][keep]))
    first = np.argmax(seen, axis=0)
    eligible = seen.any(axis=0) & (first < period) & (first + period < len(seen))
    start = first[eligible]
    pairs['repeat'] = np.column_stack((np.flatnonzero(eligible), start, start + period))
    pairs['reference'] = np.column_stack((i, t, t))
    return pairs, flipped, (int(arrivals.sum()), int(departures.sum()))


def validate(vectors):
    if (vectors.ndim != 3 or vectors.shape[-1] != 3 or not np.isfinite(vectors).all()
            or not np.allclose(np.linalg.norm(vectors, axis=-1), 1, rtol=0, atol=1e-10)):
        raise ValueError('invalid normals')


def reflect(normal, radial, flip):
    validate(normal)
    validate(radial)
    if normal.shape != radial.shape or flip.shape != normal.shape[:2]:
        raise ValueError('inconsistent shapes')
    projection = np.sum(normal * radial, axis=-1, keepdims=True) * radial
    result = np.where(flip[..., None], 2*projection - normal, normal)
    validate(result)
    return result


def summarize(ids, values, n):
    counts = np.bincount(ids, minlength=n)
    missing = tuple(np.flatnonzero(counts == 0).tolist())
    if not len(ids):
        return 0, 0, missing, None, None
    used = counts > 0
    totals = np.bincount(ids, weights=values, minlength=n)
    return (len(ids), int(used.sum()), missing,
            float((totals[used]/counts[used]).mean()), float(values.max()))


def measure(direction):
    if direction not in ('forward', 'reverse'):
        raise ValueError('unknown direction')
    poses = range(41) if direction == 'forward' else range(40, -1, -1)
    views = [turn.view(k) for k in poses]
    pairs, flipped, counts = tracks([v[1] for v in views], len(turn.IDS), 20)
    local = {}
    for mode in MODES[:-1]:
        local[mode] = np.stack([data[mode] @ rotation for rotation, _, data in views])
        validate(local[mode])
    local['Flip'] = reflect(local['Attached'], local['Smooth'], flipped)
    scores = {}
    for kind, events in pairs.items():
        ids, a, b = events.T
        for mode in MODES:
            vectors = local[mode]
            target = local['Attached'] if kind == 'reference' else vectors
            values = turn.angle(vectors[a, ids], target[b, ids])
            scores[kind, mode] = (values, summarize(ids, values, len(turn.IDS)))
    return pairs, counts, scores


def report():
    from check_return import independent
    for direction in ('forward', 'reverse'):
        pairs, counts, scores = measure(direction)
        independent(direction, pairs, counts, scores)
        print(direction, 'arrivals', counts[0], 'departures', counts[1])
        gaps = Counter(int(b-a-1) for _, a, b in pairs['gap'])
        for size, count in sorted(gaps.items()):
            print('missing_views', size, 'observations', count)
        print('type stream observations ids missing mean_deg max_deg ties')
        for kind in KINDS:
            for mode in MODES:
                values, (n, distinct, missing, mean, maximum) = scores[kind, mode]
                absent = ','.join(map(str, missing)) or 'none'
                fmt = lambda x: 'unavailable' if x is None else f'{x:.10f}'
                print(kind, mode, n, distinct, absent, fmt(mean), fmt(maximum),
                      int((values <= turn.DEG).sum()))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report()
