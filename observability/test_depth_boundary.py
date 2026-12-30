"""Distinguish a depth exclusion from its recorded reason on synthetic inputs."""
from fractions import Fraction as Q
from math import inf, nextafter
from test_matched_views import example
from test_validate import anchor, frame
from matched_views import validate_pair
from validate import EPS, camera, classify


def neighbors(x, steps):
    yield x
    for direction in (-inf, inf):
        d = x
        for _ in range(steps):
            d = nextafter(d, direction)
            yield d


def classify_one(cam, z, d):
    item = anchor('point', [0,0,z], [50,40], d)
    actual = classify(item, cam, 'ice')
    change = Q(d) - Q(z)
    signed = ('occluded' if change < -Q(EPS) else
              'depth_mismatch' if change > Q(EPS) else 'supported')
    exact = Q(z) - Q(EPS)
    rounded = float(exact)
    discrepancy = d == rounded and Q(rounded) < exact
    assert (signed != actual) == discrepancy
    assert (actual == 'supported') == (abs(change) <= Q(EPS))
    if discrepancy:
        assert (signed, actual) == ('occluded', 'depth_mismatch')
    return discrepancy


def depths():
    cam = camera(frame())
    flagged = []
    for i in range(1,65):
        z = float(i)
        step = Q(z) - Q(nextafter(z, -inf))
        frac = (Q(EPS)/step) % 1
        assert frac != Q(1,2)
        for edge in (z-EPS,z+EPS):
            for d in neighbors(edge, 1):
                differs = classify_one(cam, z, d)
                assert differs == (d == z-EPS and frac > Q(1,2))
                if differs:
                    flagged.append(i)
    assert flagged == [1, *range(3,9), *range(17,33)]
    assert len(flagged) == 23
    extra = {z for k in range(7) for t in (2.**k, 1.5*2**k, 2**k+EPS)
             for z in neighbors(t,3) if 1 <= z <= 64}
    count = 0
    for z in extra:
        for d in [*neighbors(z-EPS,1), *neighbors(z+EPS,1), z/4, 4*z]:
            count += classify_one(cam, z, d)
    assert len(extra) == 127 and count == 73
    delta = 1 - Q(1-EPS) - Q(EPS)
    assert 2.87e-17 < delta < 2.89e-17


def comparison(d, reference, both):
    plan, first, second = example()
    plan['sites']['a'] = [0,0,1]
    plan['reference_visibility']['a'][0] = reference
    for role, group in enumerate((first, second)):
        for run in group:
            point, = run['frame']['anchors']
            point['xyz_m'] = [0,0,1]
            point['sample']['pixel'] = [50,40]
            affected = run['branch'] == run['schedule'] == 0 and (both or role == 0)
            point['sample']['depth_m'] = d if affected else 1.
    return validate_pair(plan, first, second)


def roles():
    b = 1 - EPS
    for d, cause in [(1-2*EPS, 'occluded'), (nextafter(b,-inf), 'occluded'),
                     (b, 'depth_mismatch'), (nextafter(b,inf), 'visible')]:
        for both in (False, True):
            for ref in ('occluded','depth_mismatch','visible'):
                result = comparison(d, ref, both)
                if ref == cause and (both or cause == 'visible'):
                    assert result['status'] == 'matched'
                    assert result['common'] == (['a'] if cause == 'visible' else [])
                    assert result['gap'] == (cause != 'visible')
                else:
                    assert result == {'status':'invalid','reason':'reference mismatch a'}


if __name__ == '__main__':
    depths()
    roles()
    print('PASS depth thresholds and matched visibility reasons')
