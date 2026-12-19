"""Alternate material evaluation at each forecast endpoint with full support."""
from itertools import combinations_with_replacement
import math
import numpy as np


def expected(features, f, model, table, mode):
    if mode == 'neural':
        z = features.T
        for j in '123':
            z = model['w'+j].T @ z + model['b'+j].reshape(-1, 1)
            if j != '3':
                z = np.tanh(z)
        raw = z.T
    elif mode == 'table':
        # Use a dense piecewise linear design instead of adjacent knot lookup.
        direction, weights = table
        affine = np.column_stack((features, np.ones(len(f))))
        quad = [features[:,i]*features[:,j] for i,j in combinations_with_replacement(range(9),2)]
        t = np.clip(features @ direction, -1., 1.)
        knots = np.linspace(-1., 1., 24)
        hats = np.maximum(1. - 11.5*abs(t[:,None]-knots), 0.)
        local = (hats[:,:,None]*affine[:,None,:]).reshape(len(f), 240)
        raw = np.column_stack([affine, *quad, local]) @ weights
    else:
        raise ValueError(mode)
    x, y, r = np.clip(raw, -1.5, 1.5).T*f
    length = np.hypot(np.hypot(.14*x, .14*y), 1.)
    return np.column_stack((.14*x/length, .14*y/length, 1./length,
                            np.clip(.09+.42*f+.16*r, .04, 1.)))


def verify(states, arrays, model, table):
    # Rebuild probes in coordinate-major order and derive waves directly.
    assert states.shape == (512, 2, 2)
    rng = np.random.default_rng(8261)
    for j in range(4):
        phase = np.random.default_rng(100+j).uniform(0., math.tau, 4)
        uv = [((x+rng.random())/8, (y+rng.random())/8) for x in range(8) for y in range(8)]
        waves = [(3.1,1.7), (-1.9,5.7), (7.9,-2.3), (6.4,8.2)]
        angles = np.array([[math.tau*(a*u+b*v) for a,b in waves] for u,v in uv])+phase
        h = np.column_stack((np.sin(angles), np.cos(angles)))
        flat = states[j::4].ravel()
        for start in range(0,64,8):
            f = np.tile(flat,8)
            features = np.column_stack((np.repeat(h[start:start+8], len(flat), axis=0), 2*f-1))
            for mode, actual in arrays.items():
                block = actual[j::4,:,:,start:start+8,:].reshape(-1,8,4).transpose(1,0,2)
                reference = expected(features, f, model, table, mode)
                np.testing.assert_allclose(reference, block.reshape(-1,4), atol=1e-10, rtol=0)
