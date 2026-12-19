"""Follow-up on the released training comparison. Vary frost rounding only."""
from math import fsum, sqrt
from pathlib import Path
import numpy as np

import trace as audit


def quantize(x):
    return np.floor(255*x + .5)/255.


def drift(field):
    # Each cell contains sites and one or three channels.
    return (field[:, 2] - field[:, 3]) - (field[:, 0] - field[:, 1])


def inner(x, y):
    return np.mean(np.sum(x*y, axis=-1))


def loop_rms(field):
    # Independently group by weather order before subtracting the two changes.
    total = []
    for pair in field:
        for early_wet, early_dry, late_wet, late_dry in zip(*pair):
            for a, b, c, d in zip(early_wet, early_dry, late_wet, late_dry):
                total.append(((float(c)-float(a)) - (float(d)-float(b)))**2)
    return sqrt(fsum(total)/(len(field)*field.shape[2]))


def channels(q, entry):
    depth = np.maximum(-q[..., 0], 0.)
    t = np.minimum(1., depth/1.6)
    raw = .85*q[..., 1]*t*t*(3 - 2*t)
    assert np.all((0 <= raw) & (raw <= 1))
    rounded = quantize(raw)
    observed = entry[1].reshape(*raw.shape, 16)
    np.testing.assert_array_equal(np.repeat(rounded[..., None], 16, -1), observed)
    gate = entry[3].reshape(*raw.shape, 16)[..., 0]
    def render(x):
        return audit.SURFACE.material(x, gate, 'neural')
    packed = render(rounded)
    grid = render(quantize(rounded))
    np.testing.assert_array_equal(packed, grid)
    return packed, render(raw)


def run():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    events = audit.record()
    audit.check(events, audit.fixture())
    _, _, scores, images = events
    rows = Path(__file__).with_name('weather.txt').read_text().splitlines()
    published = {(s[1], s[2]): float(s[-1]) for s in map(str.split, rows)
                 if s[0] == 'modes' and s[1] != 'method'}
    values = {}
    print('method channel packed_RMS raw_RMS raw_MS residual_MS twice_cross')
    for (name, q, _, _), image in zip(scores, images[1:]):
        if name not in ('coarse', 'main', 'both', 'scaled'):
            continue
        packed, raw = channels(q, image)
        for label, indices in [('rough', slice(3, 4)), ('normal', slice(0, 3))]:
            p, u = packed[..., indices], raw[..., indices]
            a, b = drift(p), drift(u)
            r = a - b
            pieces = inner(b, b), inner(r, r), 2*inner(b, r)
            assert abs(inner(a, a) - sum(pieces)) <= 1e-14
            rms = np.array([sqrt(inner(a, a)), sqrt(inner(b, b))])
            assert abs(rms[0] - published[name, label]) <= 1.01e-9
            np.testing.assert_allclose(rms, [loop_rms(p), loop_rms(u)], rtol=0, atol=1e-14)
            values[name, label] = rms
            print(name, label, *(f'{x:.13e}' for x in (*rms, *pieces)))
    assert len(values) == 8
    print('both_minus_main channel packed raw packed_sign raw_sign')
    for label in ('rough', 'normal'):
        delta = values['both', label] - values['main', label]
        signs = ['tie' if abs(d) <= 1e-9 else 'increase' if d > 0 else 'decrease' for d in delta]
        print('difference', label, *(f'{d:.13e}' for d in delta), *signs)
    print('PASS packed rows, recorded frost, separate RMS loop, grid identity, squared decomposition')


if __name__ == '__main__':
    run()
