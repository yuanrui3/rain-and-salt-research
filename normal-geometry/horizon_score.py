"""Compare fixed original and refined codes under the frozen horizon protocol."""
from math import fsum, isfinite, sqrt
from pathlib import Path
import sys
import numpy as np
from horizon import terms
from horizon_check import AXES, polygon_scores, checked_energy
from horizon_gap import bounds, combine

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'hodge'))
from coherence import weights


def load_streams():
    from refine_score import bits
    from refine_table import parse
    from refine import refine, objective, residual
    from block_score import codec, verify, metrics
    from pair_light_score import references
    source = next(v for t, m, v, _ in references() if t == 8 and m == 'analytic')
    ref = source[:, :, :3]
    archive, _ = parse((ROOT/'hodge/refine.txt').read_text().splitlines())
    origin = (0, 0)
    pairs = {}
    for mode in ('Original', 'Site', 'Area'):
        data, count = refine(ref, origin, mode)
        if mode == 'Original':
            original = data
        if mode == 'Site':
            assert data == original
        assert len(data) == 672 and bits(original, data, origin) == count
        uv, pair = codec.decode(data, 'Linear', origin)
        verify(data, 'Linear', origin, uv, pair)
        end, point, _, down = metrics(ref, pair)
        area = np.sqrt(objective(residual(pair, ref), 'Area'))
        expected = archive['analytic', origin, mode]
        assert down == 0 and count == expected[0]
        np.testing.assert_allclose([end, point, area], expected[1:4], atol=1e-12, rtol=0)
        pairs[mode] = pair
    return ref, pairs['Area'], pairs['Original']


def filters(width):
    if width not in (0, 5):
        raise ValueError('width')
    taps = (1, 14, 1) if width else (0, 16, 0)
    mask = weights(width)
    for row, (i, j) in enumerate(np.ndindex(15, 11)):
        sites = [(13*(i+u)+j+v, a*b/256) for u, a in enumerate(taps)
                 for v, b in enumerate(taps) if a*b]
        direct = np.zeros(221)
        for k, w in sites:
            direct[k] = w
        np.testing.assert_array_equal(direct, mask[row])
        yield sites


def field(ref, pair, sites):
    normals, coefficients = [], []
    for i, w in sites:
        normals.extend(tuple(map(float, n)) for n in (pair[1,i], pair[0,i], ref[1,i], ref[0,i]))
        coefficients.extend((w, -w, -w, w))
    return normals, coefficients


def close(x, y, tol=1e-13):
    if not (isfinite(x) and isfinite(y) and abs(x-y) <= tol):
        raise ArithmeticError((x, y, tol))


def checked_site(x, y):
    paths = []
    fields = (x, y, combine(x, y, -1), combine(x, y, 1))
    for polygon in (False, True):
        data = [checked_energy(f, polygon) for f in fields]
        def lookup(f):
            return data[fields.index(f)]
        if polygon:
            # Rebuild the centre and radii independently. The sphere gap
            # is derived here from opposite polygons, prior to pooling.
            if any(not isfinite(t) or t < 0 for row in data for t in row):
                raise ArithmeticError('invalid polygon energy')
            (a,b),(c,d),(e,f),(g,k) = data
            r1 = (sqrt(a)*sqrt(b)+sqrt(c)*sqrt(d))/2
            r2 = (sqrt(e)*sqrt(k)+sqrt(g)*sqrt(f))/4
        else:
            interval = bounds(x, y, lookup)
        scores = []
        for f in (x, y):
            linear, even = lookup(f)
            if polygon:
                q = polygon_scores(f)
            else:
                q = [fsum(terms(*f, h)) for h in AXES]
            for a, b in zip(q[::2], q[1::2], strict=True):
                close((a+b)/2, (linear+even)/4)
                if min(a, b) < -1e-13:
                    raise ArithmeticError('invalid directional score')
            scores.append(q)
        gaps = [a-b for a, b in zip(*scores, strict=True)]
        if polygon:
            centre = fsum(gaps)/6
            interval = (centre, r1, r2, max(centre-r1, centre-r2),
                        min(centre+r1, centre+r2))
        if min(gaps) < interval[3]-1e-13 or max(gaps) > interval[4]+1e-13:
            raise ArithmeticError('axial gap outside bounds')
        paths.append((interval, scores, data))
    for a, b, tol in zip(*paths, (1e-12, 1e-13, 1e-13), strict=True):
        for u, v in zip(np.ravel(a), np.ravel(b), strict=True):
            close(u, v, tol)
    return paths


def decide(lo, hi):
    if not (isfinite(lo) and isfinite(hi) and lo <= hi):
        raise ArithmeticError('invalid interval')
    return 'win' if hi < -1e-12 else 'loss' if lo > 1e-12 else 'unresolved'


def summarize(rows):
    interval, scores, energies = zip(*rows, strict=True)
    gap, first, second, low, high = np.mean(interval, axis=0)
    means = np.mean(scores, axis=0)
    signs = [decide(g, g) for g in means[0]-means[1]]
    return ([gap, first, second, low, high], means, np.mean(energies, axis=0),
            [decide(low, high)] + signs)


def evaluate(ref, area, original, width):
    sites = list(filters(width))
    assert len(sites) == 165
    paths = [checked_site(field(ref, area, s), field(ref, original, s)) for s in sites]
    angular, polygon = [summarize(rows) for rows in zip(*paths, strict=True)]
    assert angular[-1] == polygon[-1]
    for a, b, tol in zip(angular[:-1], polygon[:-1], (1e-12, 1e-13, 1e-13), strict=True):
        np.testing.assert_allclose(a, b, rtol=0, atol=tol)
    def difference(pair):
        n = pair / np.linalg.norm(pair, axis=2, keepdims=True)
        return n[1]-n[0]
    x, y = (weights(width) @ (difference(pair)-difference(ref)) for pair in (area, original))
    for d, (linear, _) in zip((x, y, x-y, x+y), angular[2], strict=True):
        close(np.mean(np.sum(d*d, axis=1))/3, linear)
    return angular


def show(width, row):
    interval, scores, energies, signs = row
    def fmt(values):
        return [format(v, '.13e') for v in values]
    print('interval', width, *fmt(interval), signs[0])
    for name, values in zip(('X','Y','U','V'), energies, strict=True):
        print('energy', width, name, *fmt(values))
    for name, x, y, result in zip(('+x','-x','+y','-y','+z','-z'), *scores, signs[1:], strict=True):
        print('axis', width, name, *fmt((x, y, x-y)), result)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    streams = load_streams()
    results = [(w, evaluate(*streams, w)) for w in (5, 0)]
    for w, row in results:
        show(w, row)
