"""Verify target pairs with independent runs, component reconstruction and scalar lamps."""
from collections import defaultdict
from math import radians
from pathlib import Path
import numpy as np
from test_patch_light import point, unit
from test_patch_refinement import scalar, transitions
from transfer_light import groups, light, fixture, family, forecast, endpoints, sweep, load_model

HERE = Path(__file__).resolve().parent
LAMPS = [(0., 0.)]+[(radians(t), radians(p)) for t in (5, 15, 30, 60) for p in range(0, 360, 45)]


def oracle(c, g, base):
    x = base[c]*g[:, None, None]
    normal = np.ones_like(x)
    normal[..., :2] = .14*x[..., :2]
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    rough = .09+g[:, None]*.42*(c[:, None]/255)+.16*x[..., 2]
    return np.concatenate((np.floor(128+127.5*normal), np.floor(.5+255*rough[..., None])), axis=2).astype(int)


def compare(q):
    y = light(q)
    assert np.array_equal(y[0], light(q[:1])[0])
    different = (q[0] != q[1]).any(axis=-1)
    assert np.array_equal(y[0, ~different], y[1, ~different])
    best = None
    for t, j in zip(*np.nonzero(different), strict=True):
        for k, (theta, phi) in enumerate(LAMPS):
            values = [point(unit([int(2*v-255) for v in row[:3]]), row[3]/255, theta, phi)
                      for row in q[:, t, j]]
            np.testing.assert_allclose(values, y[:, t, j, k], atol=1e-9, rtol=0)
            key = (-abs(values[0]-values[1]), t+1, j, k)
            if best is None or key < best:
                best = key
                chosen = values
    return best, chosen


def main():
    flat = np.array([[[[128, 128, 255, 25]]]]*2)
    assert np.all(np.diff(light(flat), axis=0) == 0)
    modes = ('reference', 'neural')
    model = load_model()
    bases = [scalar(model, m, 100) for m in modes]
    starts, _, events = fixture(model)
    archive = {s[2]: tuple(map(int, s[3:5])) for s in
               map(str.split, (HERE/'patch-suffix.txt').read_text().splitlines()) if s[:2] == ['sweep', 'joint']}
    pending = {}
    sizes = defaultdict(int)
    for m, n, item in groups():
        sizes[m] += n
        if item is not None:
            key, q = item
            assert (m, key) not in pending
            pending[m, key] = q
    checks = defaultdict(list)
    for i, (z, event) in enumerate(zip(starts, events['cold'], strict=True)):
        a, b, _ = endpoints(z, event)
        _, codes = sweep(a, b)
        _, gate = forecast(z, event, family(z))
        runs = [transitions(codes, gate, base)[2] for base in bases]
        for k, m in enumerate(modes):
            edges = np.r_[0, 1+np.flatnonzero(runs[k]), len(codes)]
            for start, stop in zip(edges, edges[1:]):
                split = np.flatnonzero(runs[1-k][start:stop-1])
                if not len(split):
                    continue
                offset, = split
                nxt = start+1+offset
                key = (i, start, nxt)
                q = pending.pop((m, key))
                expected = np.stack([oracle(codes[j], gate, bases[1-k]) for j in (start, nxt)])
                np.testing.assert_array_equal(q, expected)
                (neg, t, site, lamp), values = compare(q)
                checks[m].append(((neg, *key, t, site, lamp), values, q[:, t-1, site]))
    assert not pending
    lines = iter((HERE/'transfer-light.txt').read_text().splitlines())
    for m in modes:
        assert (sizes[m], len(checks[m])) == archive[m]
        pos = sum(case[0][0] < -1e-10 for case in checks[m])
        assert next(lines) == f'{m} {sizes[m]} {len(checks[m])} {pos}'
        row, values, q = min(checks[m], key=lambda r: r[0])
        tag, *tokens = next(lines).split()
        assert tag == 'peak' and tuple(map(int, tokens[:6])) == row[1:]
        np.testing.assert_allclose(list(map(float, tokens[6:])), [-row[0], -row[0]/2], atol=1e-9, rtol=0)
        for val, color in zip(values, q, strict=True):
            tag, *tokens = next(lines).split()
            assert tag == 'target' and list(map(int, tokens[:4])) == color.tolist()
            assert abs(float(tokens[4])-val) < 1e-9
    assert next(lines, None) is None


if __name__ == '__main__':
    main()
