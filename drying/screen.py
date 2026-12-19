"""Geometry and clock screening on canonical metadata. No archive access."""
from dataclasses import dataclass
from math import isfinite
import numpy as np

CHORD = 1e-5
POWERS = (4, 16, 64)
CAMERAS = (1, 2, 3, 4)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def number(v):
    require(type(v) in (int, float) and isfinite(v), 'finite scalar required')
    return float(v)


def triple(values):
    require(type(values) in (tuple, list) and len(values) == 3, 'three components')
    return np.array([number(x) for x in values])


def direction(values):
    v = triple(values)
    length = np.linalg.norm(v)
    require(abs(length - 1) <= CHORD and v[2] > 0, 'invalid direction')
    return v/length


def standard(divisors, source, channels):
    require(source == 'independent-standard' and channels == 'BGR', 'calibration source or order')
    require(type(divisors) is dict and all(type(k) is int for k in divisors)
            and set(divisors) == set(CAMERAS), 'camera calibration keys')
    gains = np.stack([triple(divisors[k]) for k in CAMERAS])
    require(np.all(gains > 0), 'nonpositive divisor')
    return gains


def corrected(values, camera, gains):
    require(type(camera) is int and camera in CAMERAS, 'unknown camera')
    data = triple(values)
    require(np.all(data >= 0), 'negative signal')
    return data/gains[camera-1]


@dataclass(frozen=True)
class Frame:
    scan: int
    camera: int
    seconds: float
    exposures: tuple
    view: tuple
    lights: tuple


def near(u, v):
    return np.linalg.norm(u-v, axis=-1) <= CHORD


def geometry(frames):
    views, lamps, settings, times = {}, {}, {}, {}
    seen = set()
    for frame in frames:
        t, c = frame.scan, frame.camera
        require(type(t) is int and 1 <= t <= 30 and type(c) is int and c in CAMERAS,
                'bad scan or camera index')
        require((t, c) not in seen, 'duplicate scan/view')
        seen.add((t, c))
        s = number(frame.seconds)
        require(s >= 0 and s == times.setdefault(t, s), 'unmatched camera clock')
        exposure = triple(frame.exposures)
        require(0 < exposure[0] < exposure[1] < exposure[2], 'exposure order')
        require(np.array_equal(exposure, settings.setdefault(c, exposure)), 'exposure changed')
        view = direction(frame.view)
        require(type(frame.lights) in (tuple, list) and len(frame.lights), 'missing lights')
        lights = np.stack([direction(lamp) for lamp in frame.lights])
        # Use one constant design per camera so a held query stays held at all times.
        require(np.array_equal(view, views.setdefault(c, view)), 'camera changed')
        require(np.array_equal(lights, lamps.setdefault(c, lights)), 'light schedule changed')
    require(len(seen) == 120, 'incomplete sequence')
    require(all(times[i+1]-times[i] >= 36 for i in range(1, 30)), 'scan interval')
    for c in CAMERAS:
        require(not any(near(views[c], views[k]) for k in range(1, c)), 'same view')
        for i, light in enumerate(lamps[c]):
            require(not near(lamps[c][:i], light).any(), 'duplicate light')
    return views, lamps


def separate(views, lamps):
    train, excluded = [], []
    held = [(light, views[4]) for light in lamps[4]]
    for c in (1, 2, 3):
        for i, light in enumerate(lamps[c]):
            direct = near(views[c], views[4]) and near(lamps[4], light).any()
            reverse = near(light, views[4]) and near(lamps[4], views[c]).any()
            if direct or reverse:
                excluded.append((c, i))
            else:
                train.append((light, views[c]))
    require(len(train) > 0, 'no disjoint fitting rows')
    return train, held, tuple(excluded)


def jacobian(pairs, power):
    light, view = np.array(pairs).transpose(1, 0, 2)
    h = light+view
    h /= np.linalg.norm(h, axis=1)[:, None]
    cosine, q = light[:, 2], h[:, 2]
    lobe = q**power
    tilt = (light[:, :2]*(.3+.5*lobe)[:, None] +
            h[:, :2]*(.5*cosine*power*q**(power-1))[:, None])
    return np.column_stack((cosine, cosine*lobe,
                            .5*cosine*lobe*power*np.log(q), tilt))


def ranks(j):
    tolerance = 1e-8*np.linalg.svd(j, compute_uv=False)[0]
    return tuple(int(np.sum(np.linalg.svd(j[:, :k], compute_uv=False) > tolerance))
                 for k in (2, 3, 5))


def screen(frames, divisors, source, channels, within_bound):
    standard(divisors, source, channels)
    require(within_bound is None or type(within_bound) is bool, 'invalid timing evidence')
    train, held, excluded = separate(*geometry(frames))
    tests = {(arm, p): ranks(jacobian(pairs, p))
             for arm, pairs in [('fit', train), ('held', held)] for p in POWERS}
    width = all(r[:2] == (2, 3) for r in tests.values())
    return dict(counts=(len(train), len(held)), excluded=excluded, ranks=tests,
                width=width, tilts=width and all(r[2] == 5 for r in tests.values()),
                timing=within_bound is True)


def partitions(frames, divisors, source, channels, within_bound, task):
    """Return scan, camera, zero-based light indices. No sample values."""
    require(task in ('view', 'forecast'), 'unknown task')
    frames = tuple(frames)
    result = screen(frames, divisors, source, channels, within_bound)
    require(result['timing'] and result['width'], 'ineligible width measurement')
    banned = set(result['excluded'])
    fit, test, reference = set(), set(), set()
    for f in frames:
        for index in range(len(f.lights)):
            key = f.scan, f.camera, index
            if f.camera == 4:
                if task == 'view' or f.scan > 15:
                    test.add(key)
                elif f.scan == 15:
                    reference.add(key)
            elif (f.camera, index) not in banned and (task == 'view' or f.scan <= 15):
                fit.add(key)
    return fit, test, reference
