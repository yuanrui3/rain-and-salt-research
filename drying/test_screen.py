"""Constructed geometry, calibration and clock tests. No sample intensities."""
from dataclasses import replace
from math import cos, sin, radians, exp, log, hypot, dist, fsum
import numpy as np

import screen as s

GAINS = {c: (c, 2*c, 3*c) for c in range(1, 5)}
ARGS = (GAINS, 'independent-standard', 'BGR')


def ray(degrees, azimuth=0):
    t, a = radians(degrees), radians(azimuth)
    return sin(t)*cos(a), sin(t)*sin(a), cos(t)


def fixture(mode):
    scans = []
    for c, theta in enumerate((15, -30, 45, 0), 1):
        angles = (-65, -43, -27, -8, 15, 25, 37, 50) if c == 4 else (-61, -32, -8, 0, 20, 41, 55)
        lamps = tuple(ray(a) for a in angles)
        if mode != 'plane':
            lamps += (ray(18, 90), ray(38, -90), ray(65, 47), ray(43, 160))
        if mode == 'ring' and c == 4:
            lamps = tuple(ray(37, az) for az in range(0, 360, 30))
        for i in range(1, 31):
            scans.append(s.Frame(i, c, (i-1)*300, (1, 2, 5), ray(theta), lamps))
    return scans


def intensity(pair, parameters):
    light, view = pair
    d, a, lp, x, y = parameters
    def unit(v):
        return [i/hypot(*v) for i in v]
    def dot(u, v):
        return fsum(i*j for i, j in zip(u, v, strict=True))
    n = unit([x, y, 1.])
    h = unit([i+j for i, j in zip(light, view, strict=True)])
    return dot(light, n)*(d + a*dot(n, h)**exp(lp))


def differences(pairs, power):
    base = np.array([.3, .5, log(power), 0., 0.])
    step = 1e-6
    columns = []
    for direction in np.eye(5):
        u, v = base+step*direction, base-step*direction
        columns.append([(intensity(pair, u)-intensity(pair, v))/(2*step) for pair in pairs])
    return np.array(columns).T


def exclusions(frames):
    hold = next(f for f in frames if f.camera == 4)
    bad = []
    for f in frames:
        if f.scan != 1 or f.camera == 4:
            continue
        for i, l in enumerate(f.lights):
            if any(max(dist(l, a), dist(f.view, b)) <= 1e-5
                   for lamp in hold.lights for a, b in ((lamp, hold.view), (hold.view, lamp))):
                bad.append((f.camera, i))
    return tuple(sorted(bad))


def valid():
    for design in ('plane', 'spread', 'ring'):
        rows = fixture(design)
        result = s.screen(rows, *ARGS, None)
        assert not result['timing']
        assert result['excluded'] == exclusions(rows)
        assert result['excluded'] == (() if design == 'ring' else ((1, 3),))
        for name, pairs in zip(('fit', 'held'), s.separate(*s.geometry(rows))[:2], strict=True):
            for p in (4, 16, 64):
                j = s.jacobian(pairs, p)
                approx = differences(pairs, p)
                assert np.max(abs(j-approx)) < 1e-7
                threshold = 1e-8*np.linalg.norm(approx, 2)
                numeric = tuple(np.linalg.matrix_rank(approx[:, :k], tol=threshold)
                                for k in (2, 3, 5))
                assert numeric == result['ranks'][name, p]
            signs = [[intensity(pair, (.3, .5, log(16), 0., y)) for pair in pairs]
                     for y in (-.1, .1)]
            visible = np.max(abs(np.subtract(*signs))) > 1e-12
            assert visible == (design != 'plane')
            print(design, name, len(pairs), 'ranks',
                  *(''.join(map(str, result['ranks'][name, p])) for p in (4, 16, 64)),
                  'opposite_tilts_differ', visible)
        assert result['width'] == (design != 'ring')
        assert result['tilts'] == (design == 'spread')
        print('excluded per scan', len(result['excluded']))
    rows = fixture('spread')
    assert s.screen(rows[::-1], *ARGS, True)['timing']
    assert not s.screen(rows, *ARGS, False)['timing']
    gains = s.standard(*ARGS)
    for c in range(1, 5):
        np.testing.assert_allclose(s.corrected((2*c, 6*c, 15*c), c, gains), (2, 3, 5))
    # Perturb an already reciprocal pair by less than the chord tolerance.
    shifted = [replace(f, view=ray(15.0001)) if f.camera == 1 else f for f in rows]
    assert s.screen(shifted, *ARGS, None)['excluded'] == exclusions(shifted) == ((1, 3),)


def time_splits():
    rows = fixture('spread')
    for task in ('view', 'forecast'):
        fit, test, ref = s.partitions(rows, *ARGS, True, task)
        assert fit.isdisjoint(test | ref) and test.isdisjoint(ref)
        assert {camera for _, camera, _ in fit} == {1, 2, 3}
        assert {camera for _, camera, _ in test | ref} == {4}
        assert not any(c == 1 and i == 3 for _, c, i in fit)
        if task == 'forecast':
            assert max(t for t, c, i in fit) == 15
            assert min(t for t, c, i in test) == 16
            assert ref == {(15, 4, i) for i in range(12)}
            assert (len(fit), len(test)) == (480, 180)
        else:
            assert not ref and (len(fit), len(test)) == (960, 360)
        print(task, 'fit', len(fit), 'score', len(test), 'reference only', len(ref))
    for mode, flag in [('spread', None), ('spread', False), ('ring', True)]:
        try:
            s.partitions(fixture(mode), *ARGS, flag, 'forecast')
        except ValueError as error:
            assert str(error) == 'ineligible width measurement'
            continue
        raise AssertionError('unsafe allocation')


def invalid():
    rows = fixture('spread')
    f = rows[0]
    def first(**kw):
        return [replace(f, **kw)] + rows[1:]
    def camera(**kw):
        return [replace(r, **kw) if r.camera == 1 else r for r in rows]
    def time(t):
        return [replace(r, seconds=t) if r.scan == 2 else r for r in rows]
    broken = [
        rows[:-1], rows+[f], first(scan=31), first(camera=True),
        first(seconds=1), first(seconds=float('nan')), time(35), time(-1),
        first(exposures=(1, 2, 6)), first(exposures=(1, 1, 5)), first(exposures=(0, 1, 2)),
        first(view=(1, 1, 1)), first(view=ray(150)), first(view=ray(12)),
        first(lights=()), first(lights=f.lights[::-1]), camera(view=ray(0)),
        camera(lights=f.lights+(f.lights[0],)), camera(lights=((0, 0, float('nan')),)),
    ]
    tests = [(r, *ARGS, None) for r in broken] + [
        (rows, GAINS, 'sample-fit', 'BGR', None), (rows, GAINS, ARGS[1], 'RGB', None),
        (rows, *ARGS, 1), (rows, {}, *ARGS[1:], None),
        (rows, {**GAINS, 4: (1, 2, 0)}, *ARGS[1:], None),
        (rows, {**GAINS, 4: (1, 2, float('inf'))}, *ARGS[1:], None)]
    for i, case in enumerate(tests):
        try:
            s.screen(*case)
        except ValueError:
            continue
        raise AssertionError(('accepted invalid record', i))
    print('rejected', len(tests), 'invalid inputs')
    print('PASS clock, calibration, angular exclusions and central differences')


if __name__ == '__main__':
    valid()
    time_splits()
    invalid()
