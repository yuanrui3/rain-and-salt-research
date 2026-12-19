"""Exhaustive registered-patch comparison for Codes.md."""
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from acquisition.verify import material
from materials.ice import evaluate, load_model

N = 218
UV = np.array(list(product((.125, .375, .625, .875), repeat=2)))
P = len(UV)
EPS = 1e-10


def same(x, y):
    np.testing.assert_allclose(x, y, atol=EPS, rtol=0, equal_nan=False)


def scalar(point, f, mode):
    if mode == 'base':
        return (0., 0., 1., .09+.42*f)
    if mode != 'frozen':
        return material(point, f, mode)
    # Recover the ungated slopes and roughness change at half frost.
    x, y, z, r = material(point, .5, 'neural')
    raw = np.array([2*f*x/z, 2*f*y/z, 1.])
    normal = raw/np.linalg.norm(raw)
    return (*normal, .09+2*f*(r-.09))


def patch(mode, model):
    table = np.stack([evaluate(UV, i/255, 0, 1, model, mode) for i in range(N)])
    same(table, [[scalar(p, i/255, mode) for p in UV] for i in range(N)])
    return table


def shifts(f):
    # Positive shifts and their reversals have identical squared distances.
    # Zero contributes N^2 cases of zero. Centre to control cancellation.
    total, count, peaks = 0., N*N, [0.]
    for k in range(1, N):
        inc = f[k:] - f[:-k]
        n = len(inc)
        count += 2*n*n
        z = inc - inc.mean(axis=0)
        total += 4*n*np.sum(z*z)
        norms = np.sum(z*z, axis=1)
        peaks.append(np.max(norms[:, None]+norms[None, :]-2*(z @ z.T)))
        if k == 1:
            one = (2*n*n, 2*np.sum(z*z)/n, peaks[1])
        if np.sqrt(peaks[k]) > min(k, N-1-k)*np.sqrt(peaks[1]) + EPS:
            raise AssertionError('one-code bound')
    return (count, total/count, max(peaks)), one


def diagonals(f):
    # Compare all sums F(x)+F(v) with F(y)+F(u) at fixed x+v=y+u.
    # Keep only x <= v and restore both orders with integer multiplicity.
    total, count, peak = 0., 0, 0.
    for s in range(2*N-1):
        i = np.arange(max(0, s-N+1), s//2+1)
        rows = f[i]+f[s-i]
        mult = 1+(2*i != s).astype(int)
        weights = mult[:, None]*mult[None, :]
        delta = rows[:, None, :]-rows[None, :, :]
        distances = np.einsum('ijk,ijk->ij', delta, delta)
        total += (distances*weights).sum()
        count += int(weights.sum())
        peak = max(peak, distances.max())
    return count, total/count, peak


def adjacent(f):
    early = f[None, :-1, :] - f[:-1, None, :]
    late = f[None, 1:, :] - f[1:, None, :]
    delta = late-early
    squared = np.einsum('ijk,ijk->ij', delta, delta)
    return 2*squared.size, squared.mean(), squared.max()


def metrics(table):
    f = table.reshape(N, -1)/np.sqrt(P)
    all_shifts, one = shifts(f)
    same(all_shifts, diagonals(f))
    same(one, adjacent(f))
    same(all_shifts[0], (2*N**3+N)//3)
    same(one[0], 2*(N-1)**2)
    return np.sqrt([*all_shifts[1:], *one[1:]])


def run():
    for channels in (1, 3):
        linear = np.arange(N)[:, None, None]*np.arange(1, channels+1)[None, None, :]
        same(metrics(np.repeat(linear, P, axis=1)/255), 0.)
    model = load_model()
    reference = patch('reference', model)
    print('all', (2*N**3+N)//3, 'one', 2*(N-1)**2)
    print('mode statistic channel all_rms all_max one_rms one_max')
    for mode in ('reference', 'base', 'frozen', 'neural'):
        field = reference if mode == 'reference' else patch(mode, model)
        tasks = [('drift', field)]
        if mode != 'reference':
            tasks.append(('error', field-reference))
        for label, data in tasks:
            for channel, part in [('roughness', data[..., 3:]), ('normal', data[..., :3])]:
                result = metrics(part)
                if label == 'drift' and (mode == 'base' or
                                         (mode == 'frozen' and channel == 'roughness')):
                    same(result, 0.)
                print(mode, label, channel, *('%.12f' % v for v in result))


if __name__ == '__main__':
    run()
