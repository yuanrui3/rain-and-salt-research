"""Check the writer, archived scores and decisions using a separate path."""
from math import atan2, fsum, hypot, sqrt
from itertools import product
from pathlib import Path
import numpy as np
from check_writer import blocks, write
from pair_reader import meridian
from test_pair_reader import replay
import normal_pair as codec

HERE = Path(__file__).resolve().parent
MODES = ('Separate', 'Coupled', 'Chart', 'Linear', 'Arc')
SPATIAL = ('Direct', 'Cosine', 'Split')
PRIMARY = (12, 'analytic', 'Split', 'out')


def polar(n):
    x, y, z = n
    r = hypot(x, y)
    return -np.array([x, y])*(atan2(r, z)/r if r else 1.)


def independent(source):
    a, b = source
    north = np.array([[polar(n) for n in image] for image in source])
    slopes = np.array([[(-x/z, -y/z) for x, y, z in image] for image in source])
    # Derive the half angle from the two original unit vectors.
    arc = []
    for x, y, area in zip(a, b, np.cross(a, b), strict=True):
        shift = polar(x+y)
        theta = atan2(hypot(*area), x@y)/2
        u = y-x
        if theta:
            u *= theta/hypot(*u)
        local = meridian(shift).T@u
        assert abs(local[2]) < 2e-14
        arc.append([shift, -local[:2]])
    def mid(x):
        return np.stack([np.mean(x, axis=0), np.diff(x, axis=0)[0]/2])
    return dict(zip(MODES, [slopes, mid(slopes), north, mid(north),
                            np.array(arc).transpose(1, 0, 2)], strict=True))


def layouts(coords, incoming):
    result = {s: b'' for s in SPATIAL}
    for field in coords:
        edge, rest = [[], []], [[], []]
        for site, xy in enumerate(field):
            i, j = divmod(site, 13)
            for axis, pos, last in ((0, i, 16), (1, j, 12)):
                target = rest if pos == (0 if incoming else last) else edge
                target[axis].append(xy[axis])
        transforms = blocks(np.array(edge[0]+edge[1]))
        tail = b''.join(write(np.array(side), 4) for side in rest)
        for name in SPATIAL:
            result[name] += b''.join(write(a, 4) for a in transforms[name])+tail
    return result


def measures(src, dst):
    off, on = src
    left, right = dst
    errors = np.stack((left-off, right-on))
    endpoint = sqrt(fsum(x*x for x in errors.flat)/442)
    common = sqrt(fsum((x+y)**2 for x, y in zip(errors[0].flat, errors[1].flat))/884)
    original, output = on-off, right-left
    response = sqrt(fsum(x*x for x in (output-original).flat)/221)
    lengths, directions = [], []
    for u, v in zip(original, output, strict=True):
        lengths.append((hypot(*u)-hypot(*v))**2)
        directions.append(2*(hypot(*u)*hypot(*v)-u@v))
    return np.array([endpoint, response, common, fsum(lengths)/221, fsum(directions)/221])


def scores(records, lines):
    lines = iter(lines)
    assert next(lines).split()[-5:] == ['E', 'D', 'C', 'length2', 'direction2']
    expected = {}
    for line in lines:
        t, material, space, grid, mode, size, flag, count, *values = line.split()
        key = (int(t), material, space, grid, mode)
        assert key not in expected
        expected[key] = (size, flag, count, values)
    checked = {}
    for t, material, normals in records:
        reference = independent(normals)
        for incoming in (False, True):
            grid = 'in' if incoming else 'out'
            recovered = {}
            for mode in MODES:
                args = (mode, incoming)
                np.testing.assert_allclose(reference[mode], codec.fields(normals, mode),
                                           atol=2e-14, rtol=0)
                payloads = layouts(reference[mode], incoming)
                for name, raw in payloads.items():
                    key = t, material, name, grid, mode
                    size, flag, count, values = expected.pop(key)
                    assert len(raw) == 476 == int(size)
                    assert raw == codec.encode(normals, args[0], name, args[1]), key
                    try:
                        rebuilt = codec.decode(raw, mode, name, incoming)
                    except ValueError:
                        assert flag == 'decode' and [count]+values == ['-']*6
                        checked[key] = None
                        continue
                    downward = sum(z <= 0 for branch in rebuilt for x, y, z in branch)
                    assert int(count) == downward
                    assert flag == ('down' if downward else 'ok')
                    observed = measures(normals, rebuilt)
                    np.testing.assert_allclose(list(map(float, values)), observed,
                                               atol=2e-14, rtol=0)
                    checked[key] = None if downward else observed
                    if key[:4] == PRIMARY:
                        recovered[mode] = rebuilt
            if (t, material, 'Split', grid) == PRIMARY and len(recovered) == 5:
                for mode, branch in zip(MODES, replay(normals), strict=True):
                    np.testing.assert_allclose(branch, recovered[mode], atol=1e-12, rtol=0)
    assert not expected
    return checked


def decisions(scores, text):
    lines = iter(text)
    verdict = next(lines)
    assert next(lines).split()[-3:] == ['E_D', 'delta_E', 'delta_D']
    pairs = [('Arc', 'Linear'), ('Coupled', 'Separate'),
             ('Chart', 'Separate'), ('Linear', 'Chart')]
    def category(case, a, b):
        x, y = scores[case+(a,)], scores[case+(b,)]
        if x is None or y is None:
            return 'XX', None
        diff = x[:2]-y[:2]
        signs = ['T' if abs(d) <= 1e-12 else 'L' if d > 0 else 'W' for d in diff]
        return ''.join(signs), diff
    for t in (12, 8):
        for a, b in pairs:
            tag, delta = category((t, *PRIMARY[1:]), a, b)
            words = next(lines).split()
            assert words[:5] == ['check', str(t), a, b, tag]
            if delta is None:
                assert words[5:] == ['-', '-']
            else:
                np.testing.assert_allclose(list(map(float, words[5:])), delta,
                                           atol=4e-14, rtol=0)
            if (t, a) == (12, 'Arc'):
                accepted = tag[0] in ('W','T') and tag[1] == 'W'
                assert verdict == 'primary Arc Linear '+('pass' if accepted else 'fail')
    labels = [''.join(c) for c in product('WTL', repeat=2)]+['XX']
    assert next(lines).split()[5:] == labels
    cases = {k[:4] for k in scores} - {PRIMARY}
    for s, (a, b) in product(SPATIAL, pairs):
        words = next(lines).split()
        tags = [category(k, a, b)[0] for k in cases if k[2] == s]
        assert words[:5] == ['other', s, a, b, str(len(tags))]
        assert list(map(int, words[5:])) == [tags.count(tag) for tag in labels]
    assert next(lines, None) is None


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from trace import inputs
    checked = scores(inputs(), (HERE/'pair_scores.txt').read_text().splitlines())
    assert len(checked) == 810
    decisions(checked, (HERE/'pair_decisions.txt').read_text().splitlines())
    print('PASS writer, component sums, primary file replay and paired comparison checks')
