"""Signed differences for a fixed integer pairing. Input axes are byte, site, channel."""
import numpy as np

LIMIT = 1/255
TOL = 1e-12


def close(a, b):
    np.testing.assert_allclose(a, b, rtol=0., atol=TOL, equal_nan=False)


def chord(x, alternate):
    if alternate:
        return np.hypot(np.hypot(x[..., 0], x[..., 1]), x[..., 2])
    return np.linalg.norm(x[..., :3], axis=-1)


def analysis(data, alternate=False):
    n, sites, channels = data.shape
    assert n >= 4 and n % 2 == 0 and sites > 0 and channels == 4
    assert np.isfinite(data).all()
    close(chord(data, alternate), 1.)
    if alternate:
        i = np.array([j//2*2 for j in range(n)])
        pairs = [(a, b) for a in range(0, n, 2) for b in range(a+2, n, 2)]
        u, v = np.array(pairs).T
    else:
        i = np.arange(n) & ~1
        u, v = 2*np.array(np.triu_indices(n//2, k=1))
    diffs = data[u]-data[v]
    distances = np.stack((chord(diffs, alternate), abs(diffs[..., 3])), axis=-1)
    separation = distances.max(axis=(1, 2))
    k = int(np.argmin(separation))
    site, channel = np.unravel_index(distances[k].argmax(), (sites, 2))
    residual = data[i]-data
    normal = chord(residual, alternate)
    where = np.unravel_index(normal.argmax(), normal.shape)
    # Every even input has zero error. It represents the mask-zero option too.
    dr = residual[..., 3]
    assert np.all(dr[::2] == 0.)
    spans = dr.max(axis=0)-dr.min(axis=0)
    s = int(spans.argmax())
    bounds = np.array([separation[k], spans[s], 2*normal[where]])
    witnesses = ((u[k], v[k], site, ('normal', 'rough')[channel]),
                 (dr[:, s].argmax(), dr[:, s].argmin(), s),
                 (where[0], i[where[0]], where[1]))
    return distances, residual, normal, spans, bounds, witnesses


def verify_pairs(fields, independent, result):
    # Every ordered pair including equal indices, with 25 mask pairs.
    # First subtract responses, then independently subtract endpoint errors.
    assert fields.shape == independent.shape and fields.shape[0] == 5
    indices = np.arange(fields.shape[1])
    reps = indices-indices%2
    max_normal = 0.
    for s in range(fields.shape[2]):
        original = fields[:, :, s].reshape(-1, 4)
        decoded = fields[:, reps, s].reshape(-1, 4)
        alt = independent[:, :, s].reshape(-1, 4)
        alt_error = np.repeat(alt[::2], 2, axis=0)-alt
        scalar = 0.
        for start in range(0, len(original), 64):
            rows = slice(start, start+64)
            target = original[rows, None]-original[None]
            difference = (decoded[rows, None]-decoded[None])-target
            separate = alt_error[rows, None]-alt_error[None]
            close(difference[..., 3], separate[..., 3])
            d = chord(difference, False)
            close(d, chord(separate, True))
            max_normal = max(max_normal, d.max())
            scalar = max(scalar, abs(difference[..., 3]).max())
        close(scalar, result[3][s])
    assert max_normal <= result[4][2]+TOL
    return max_normal


def decide(bounds):
    assert np.isfinite(bounds).all()
    if np.min(abs(bounds-LIMIT)) <= TOL:
        raise ValueError('decision too close to tolerance')
    return bool(bounds[0] > LIMIT), bool(max(bounds[1:]) <= LIMIT)
