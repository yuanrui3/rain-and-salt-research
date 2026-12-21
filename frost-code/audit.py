"""Separate frozen readout from its public constants. No calls into ice.py."""
from pathlib import Path
import numpy as np

WEIGHTS = Path(__file__).resolve().parents[1]/'materials'/'calibration.npz'


def residuals(mode):
    uv = [(i/8, j/8) for i in (1, 3, 5, 7) for j in (1, 3, 5, 7)]
    waves = np.array([(3.1, 1.7), (-1.9, 5.7), (7.9, -2.3), (6.4, 8.2)])
    phases = np.random.default_rng(100).random(4)
    t = 2*np.pi*(np.einsum('ij,kj->ik', uv, waves)+phases)
    s, c = np.sin(t), np.cos(t)
    state = (2*np.arange(218)-255)/255.
    if mode == 'neural':
        x = np.empty((218, 16, 9))
        x[:, :, :4], x[:, :, 4:8], x[:, :, 8] = s, c, state[:, None]
        with np.load(WEIGHTS, allow_pickle=False) as weights:
            for layer in '123':
                x = np.einsum('ijk,kl->ijl', x, weights['w'+layer])+weights['b'+layer]
                if layer != '3':
                    x = np.tanh(x)
    else:
        assert mode == 'reference'
        a = np.array([.44, -.32, .18, .26])
        height = (c*a).sum(axis=1)
        ridge = np.tanh(.9*state[:, None]+3.2*height)
        dirs = waves/np.hypot(*waves.T)[:, None]
        raw = np.einsum('ij,j,jk->ik', s, a, dirs)
        x = np.empty((218, 16, 3))
        x[:, :, :2] = raw*(1.38-.73*ridge**2)[..., None]
        x[:, :, 2] = .68*ridge+.22*c[:, 2]*s[:, 0]
    return np.maximum(-1.5, np.minimum(1.5, x))


def reconstruct(residual, mask):
    gate = (mask*np.arange(218)/255.)[:, None]
    sx, sy, z = residual.transpose(2, 0, 1)
    x, y = .14*gate*sx, .14*gate*sy
    scale = 1/np.hypot(1., np.hypot(x, y))
    return np.stack((x*scale, y*scale, scale, .09+gate*(.42+.16*z)), axis=-1)


def independent_distances(data):
    # Loop over sites, avoiding a shared reduction or distance expression.
    worst = np.zeros((218, 218, 2))
    for site in data.transpose(1, 2, 0):
        dx, dy, dz, dr = [np.subtract.outer(x, x) for x in site]
        worst[..., 0] = np.maximum(worst[..., 0], np.hypot(np.hypot(dx, dy), dz))
        worst[..., 1] = np.maximum(worst[..., 1], abs(dr))
    return worst
