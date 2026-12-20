"""Independent floating-point sampling and direct squared loss subtraction."""
from itertools import product

import numpy as np

from geometry import GRID, MODES


def sample(image, shift):
    x, y = shift
    if not max(abs(x), abs(y)) <= 1 or not np.isfinite([x,y]).all():
        raise ValueError('outside interior margin')
    a, b = np.meshgrid(np.arange(1, 16)+x, np.arange(1, 12)+y, indexing='ij')
    # Tent weights on the full grid also handle exact endpoints.
    ax = np.maximum(1-np.abs(a[:, 0, None]-np.arange(17)), 0)
    by = np.maximum(1-np.abs(b[0, :, None]-np.arange(13)), 0)
    return np.einsum('ix,jy,xyc->ijc', ax, by, image, optimize=True)


def direct(first, second, target, radius):
    p, q = [a[1, 1:-1, 1:-1]-a[0, 1:-1, 1:-1] for a in (first, second)]
    def losses(ref):
        return np.sum((p-ref)**2, axis=-1)-np.sum((q-ref)**2, axis=-1)
    corners = list(product((radius, 0., -radius), repeat=2))
    frames = np.array([[sample(branch, s) for s in corners] for branch in target])
    pairs = losses(frames[1, :, None]-frames[0, None, :])
    assert pairs.shape == (9, 9, 15, 11)
    costs = pairs.mean(axis=(2, 3))
    same = costs.diagonal()
    result = [(extreme(same), extreme(costs), extreme(pairs,axis=(0, 1)).mean())
              for extreme in (np.min, np.max)]
    # Distinct interior samples in the same and different quadrants.
    for u,v in ((.2, -.7), (-.63, -.41), (.75, .35), (-.43, .2)):
        off = sample(target[0], (u*radius, v*radius))
        on = sample(target[1], (u*radius, v*radius))
        other = sample(target[1], (-v*radius, u*radius))
        for j, response in enumerate((on-off, other-off)):
            gap = losses(response).mean()
            assert result[0][j]-1e-12 <= gap <= result[1][j]+1e-12
    return dict(zip(MODES, zip(*result)))


def verify(fields, bounds):
    from geometry import Bounds
    first, second, target = fields
    flipped = Bounds(second, first, target)
    swapped = Bounds(*(v[::-1] for v in fields))
    for i in (0, GRID//4, GRID):
        expected = direct(*fields, i/GRID)
        prior = None
        for mode in MODES:
            lo,hi = bounds.integers(mode, i)
            assert bounds.denominator == flipped.denominator == swapped.denominator
            assert flipped.integers(mode, i) == (-hi, -lo)
            assert swapped.integers(mode, i) == (lo, hi)
            if prior is not None:
                assert lo <= prior[0] <= prior[1] <= hi
            prior = lo,hi
            np.testing.assert_allclose(bounds.values(mode, i), expected[mode],
                                       rtol=0, atol=1e-12)
