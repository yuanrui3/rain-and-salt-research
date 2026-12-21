"""All input pairs on the registered patch. See Plan.md before running."""
from pathlib import Path
import sys
import numpy as np
from audit import residuals, reconstruct, independent_distances
from partition import optimize, suffix, uniform, decode, first_saving

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'shelter'))
import check as surface

N = 218
BUDGETS = (1/510, 1/255, 2/255)
TOL = 1e-12


def close(x, y):
    np.testing.assert_allclose(x, y, atol=TOL, rtol=0, equal_nan=False)


def errors(x, y):
    d = x-y
    return np.stack((np.linalg.norm(d[..., :3], axis=-1), abs(d[..., 3])), axis=-1)


def compare(mode):
    indices = np.arange(N)
    f = indices/255.
    corrections = residuals(mode)
    for mask in (1., .75, .5, .25, 0.):
        data = surface.material(f, np.full_like(f, mask), mode)
        alt = reconstruct(corrections, mask)
        assert data.shape == alt.shape == (N, 16, 4)
        close(data, alt)
        close(np.linalg.norm(data[..., :3], axis=-1), 1.)
        e = errors(data[:, None], data[None, :])
        independent = independent_distances(alt)
        close(e.max(axis=2), independent)
        if mask == 1.:
            full, sites = data, e
            original = e.max(axis=(2, 3))
            check = independent.max(axis=2)
        else:
            assert (e <= sites+TOL).all()
            close(e[..., 1], mask*sites[..., 1])
    assert np.all(original[indices, indices] == 0)
    for eps in BUDGETS:
        for distances in (original, check):
            assert np.min(abs(distances-eps)) > TOL
        assert np.array_equal(original <= eps, check <= eps)
    return full, original


def summarize(kind, bins, full, distance):
    labels = decode(N, bins)
    e = errors(full, full[labels])
    close(e.max(axis=(1, 2)), distance[np.arange(N), labels])
    row = [kind, len(bins)]
    for channel in e.transpose(2, 0, 1):
        i, j = np.unravel_index(channel.argmax(), channel.shape)
        row += [format(channel[i, j], '.10e'), i, labels[i], j]
    print(*row, ''.join('Y' if e.max() <= t else 'N' for t in BUDGETS))
    return e.max()


def run():
    for mode in ('neural', 'reference'):
        full, distance = compare(mode)
        print(mode, 'bins normal i rep site rough i rep site pass')
        for width in range(5, 9):
            err = summarize('uniform'+str(width), uniform(N, min(N, 2**width)), full, distance)
            if width == 8:
                assert err == 0
        for j, eps in enumerate(BUDGETS):
            ok = distance <= eps
            bins = optimize(ok)
            k = len(bins)
            assert k == suffix(ok)
            assert ok[np.arange(N), decode(N, bins)].all()
            err = summarize('minimum'+str(j), bins, full, distance)
            assert err <= eps
            summarize('equal'+str(j), uniform(N, k), full, distance)
            print('width', (k-1).bit_length(), 'header', 1+2*k, 'first_saving', first_saving(k))
            print('code', *(f'{end}/{r}' for end, r in bins))
            if j == 0:
                print('six_bits_sufficient', k <= 64)
    print('PASS two evaluators, all masks sampled as planned, byte pairs and optimal counts')


if __name__ == '__main__':
    run()
