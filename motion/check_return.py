"""Separate scalar replay. Check each track and angle before pooling."""
from math import atan, cos, degrees, fsum, hypot, radians, sin
from audit import distance, polar


def independent(direction, pairs, counts, scores):
    assert direction in ('forward', 'reverse')
    modes = ('Attached', 'Smooth', 'Sliding', 'Flip')
    kinds = ('adjacent', 'gap', 'repeat', 'reference')
    assert set(scores) == {(k, m) for k in kinds for m in modes}
    events = {k: [] for k in kinds}
    expected = {key: [] for key in scores}
    entries = exits = 0
    for h, lat in enumerate((-20, 0, 20)):
        b = radians(lat)
        for j in range(72):
            anchor = h*72 + j
            u = radians(2.5 + 5*j)
            norm = hypot(.12*sin(5*u+b), .08*cos(3*u-2*b))
            tilt = degrees(atan(norm))
            actual = {}
            reversed_detail = False
            previous = None
            for t in range(41):
                pose = t if direction == 'forward' else 40-t
                phase = u + radians(18*pose)
                if cos(phase)*cos(b) < .6:
                    if previous == t-1:
                        exits += 1
                    continue
                if t and previous != t-1:
                    entries += 1
                    if previous is not None:
                        reversed_detail = not reversed_detail
                actual[t] = (polar(u, b, phase), reversed_detail)
                previous = t
            times = list(actual)
            for t in times:
                assert t > 20 or t+20 in actual
            def add(kind, a, z):
                events[kind].append((anchor, a, z))
                ref = kind == 'reference'
                expected[kind, 'Attached'].append(0.)
                expected[kind, 'Smooth'].append(tilt if ref else 0.)
                target = polar(u, b, u) if ref else actual[z][0]
                expected[kind, 'Sliding'].append(distance(actual[a][0], target))
                opposite = actual[a][1] if ref else actual[a][1] != actual[z][1]
                expected[kind, 'Flip'].append(2*tilt if opposite else 0.)

            for t in times:
                add('reference', t, t)
            for a, z in zip(times, times[1:]):
                add('adjacent' if a+1 == z else 'gap', a, z)
            if times and times[0] < 20:
                add('repeat', times[0], times[0]+20)

    assert counts == (entries, exits)
    for kind in kinds:
        assert events[kind] == list(map(tuple, pairs[kind]))
        for mode in modes:
            values, (n, unique, missing, mean, maximum) = scores[kind, mode]
            groups = {}
            wanted = expected[kind, mode]
            for event, x, y in zip(events[kind], values, wanted, strict=True):
                assert abs(x-y) <= 1e-9 and (x <= 1e-9) == (y <= 1e-9)
                groups.setdefault(event[0], []).append(y)
            assert (n, unique) == (len(wanted), len(groups))
            assert missing == tuple(i for i in range(216) if i not in groups)
            if not groups:
                assert mean is maximum is None
                continue
            avg = fsum(fsum(group)/len(group) for group in groups.values())/len(groups)
            assert abs(mean - avg) <= 1e-9 and abs(maximum - max(wanted)) <= 1e-9
