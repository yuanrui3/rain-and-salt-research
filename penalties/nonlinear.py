"""Offset averages through a fixed material on invented quarter-code records."""

from itertools import product
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from materials.ice import evaluate, load_model


def same(a, b):
    np.testing.assert_allclose(a, b, rtol=0, atol=1e-12, equal_nan=False)


def contrast(x):
    return (x[:, 0]-x[:, 1])-(x[:, 2]-x[:, 3])


def energy(x):
    return (x*x).sum(-1).mean(-1)


def calc(table, mode, channel):
    # Table indices are quarter codes above 20.
    grid = np.array(list(product(range(9), repeat=4)))
    truth = contrast(table[grid])
    samples = np.stack([contrast(table[4*((grid+j)//4)]) for j in range(4)])
    mean = samples.mean(0)
    shared = energy(samples-mean).mean(0)
    w = np.array([1, -1, -1, 1])
    f = (grid % 4)/4
    base = table[4*(grid//4)]
    jump = table[np.minimum(8, 4*(grid//4+1))]-base
    expected = np.einsum('i,nijk->njk', w, base+f[:, :, None, None]*jump)
    same(mean, expected)
    cov = np.minimum(f[:, :, None], f[:, None, :])-f[:, :, None]*f[:, None, :]
    gram = np.einsum('nisk,njsk->nij', jump, jump)/table.shape[1]
    same(shared, np.einsum('i,j,nij,nij->n', w, w, cov, gram))
    independent = np.einsum('nii,nii->n', gram, cov)
    for record in ((1, 0, 0, 0), (3, 1, 0, 0)):
        idx, = np.flatnonzero(np.all(grid == record, axis=1))
        offsets = np.array(list(product(range(4), repeat=4)))
        draws = contrast(table[4*((grid[idx]+offsets)//4)])
        same(draws.mean(0), mean[idx])
        same(energy(draws-mean[idx]).mean(), independent[idx])
    bias = np.sqrt(energy(mean-truth))
    integer = (grid % 4 == 0).all(1)
    equal = (grid == grid[:, :1]).all(1)
    same(bias[integer | equal], 0)
    same(shared[integer | equal], 0)
    same(independent[integer], 0)
    if mode == 'linear':
        same(bias, 0)
        return
    gap = np.sqrt(shared)-np.sqrt(independent)
    print(mode, channel, 'bias count', (bias > 1e-12).sum(),
          'max %.10e pooled %.10e' % (bias.max(), np.sqrt(np.mean(bias*bias))))
    print('spread shared %.10e independent %.10e' %
          (np.sqrt(shared.mean()), np.sqrt(independent.mean())),
          'lower tie higher', (gap < -1e-12).sum(), (abs(gap) <= 1e-12).sum(),
          (gap > 1e-12).sum())


if __name__ == '__main__':
    calc(np.arange(9.)[:, None, None], 'linear', 'input')
    uv = np.array(list(product((.125, .375, .625, .875), repeat=2)))
    net = load_model()
    for mode in ('reference', 'neural'):
        table = np.stack([evaluate(uv, (20+j/4)/255, 0, 1, net, mode) for j in range(9)])
        calc(table[:, :, 3:], mode, 'roughness')
        calc(table[:, :, :3], mode, 'normal')
