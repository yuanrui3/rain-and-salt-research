"""Verify all scores by coordinate loops and a pinned vertex solve."""
from math import hypot, sqrt, fsum
import numpy as np
import edge_code as ec
from test_edge_code import same, read
from check_writer import verify
from trace import inputs, measure


def fields(normal, incoming):
    slopes = []
    for branch in normal:
        table = {}
        for k, (u, v, z) in enumerate(branch):
            assert z > 0
            same(hypot(u, v, z), 1.)
            table[divmod(k, 13)] = (-u/z, -v/z)
        slopes.append(table)
    base, on = slopes
    values = []
    locations = {}
    for axis in range(2):
        for i, j in base:
            if (i, j)[axis] == ((0 if incoming else 16), (0 if incoming else 12))[axis]:
                assert base[i, j][axis] == on[i, j][axis]
                continue
            locations[i, j, axis] = len(values)
            values.append(on[i, j][axis]-base[i, j][axis])

    def normal_loss(encoded):
        def distances():
            for k, ((i, j), (u, v)) in enumerate(base.items()):
                def component(axis, value):
                    loc = locations.get((i, j, axis))
                    return value if loc is None else value+encoded[loc]
                x, y = component(0, u), component(1, v)
                length = hypot(x, y, 1.)
                a, b, c = normal[1, k]
                yield (x/length+a)**2 + (y/length+b)**2 + (1/length-c)**2
        return sqrt(fsum(distances())/221)
    return np.asarray(values), normal_loss


def invented():
    from trace import slopes, assign, rebuild
    rng = np.random.default_rng(7362)
    for shift in (False, True):
        for i, j in ((1, 1), (15, 11), (8, 6), (12, 3)):
            off = rng.normal(size=(221, 3))
            off[:, 2] = 3.
            on = off.copy()
            on[i*13+j, :2] *= -1
            normals = np.stack([off, on])
            normals /= np.linalg.norm(normals, axis=2, keepdims=True)
            values, norm = fields(normals, shift)
            before, after = map(slopes, normals)
            same(assign(after-before, shift), values)
            same(norm(values), 0.)
            sample = rng.random(412)*.1
            same(norm(sample), np.linalg.norm(rebuild(before, sample, shift)-normals[1])/sqrt(221))


def run():
    invented()
    d = ec.operators()[0][:, 1:]
    pinned = d @ np.linalg.solve(d.T @ d, d.T)
    count, zero = 0, 0
    for time, material, source in inputs():
        for incoming in (False, True):
            e, normal_loss = fields(source, incoming)
            assert len(e) == 412
            verify(e, ec.encode)
            same(normal_loss(e), 0.)
            g = pinned @ e
            c = e-g
            same(ec.project(e), [g, c])
            fraction, rows = measure(source, incoming)
            if time in (2, 14, 16):
                assert not e.any() and fraction is None
                zero += 1
            else:
                assert e.any()
                same(fraction, fsum(v*v for v in c)/fsum(v*v for v in e))
            for label, (size, loss, appearance) in rows.items():
                if label in ec.LAYOUT:
                    raw = ec.encode(label, e)
                    assert size == len(raw) == (197 if label == 'Height' else 214)
                    q = ec.basis(label)
                    coeff = read(raw, label)
                    estimate = q @ coeff
                    spectral_error = np.sum((q.T @ e-coeff)**2)
                    if label == 'Height':
                        spectral_error += c @ c
                        same(pinned @ estimate, estimate)
                        assert loss+1e-12 >= rows['Limit'][1]
                    same(spectral_error, loss**2*412)
                else:
                    assert size == 0 and label in ('Limit', 'Zero')
                    estimate = g if label == 'Limit' else np.zeros(412)
                err = e-estimate
                p = pinned @ err
                same(err @ err, p @ p + (err-p) @ (err-p))
                same(loss, sqrt(fsum(v*v for v in err)/412))
                same(appearance, normal_loss(estimate))
                if not e.any():
                    assert not estimate.any() and loss == 0 and appearance <= 1e-12
                count += 1
    assert count == 324 and zero == 18
    print('PASS 324 edge and normal errors, 18 zero cases, both assignment rules')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
