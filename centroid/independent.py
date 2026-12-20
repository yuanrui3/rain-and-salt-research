"""Reevaluate the signed planes directly at all four rectangle corners."""
from itertools import product
from math import radians, sin
import numpy as np

import verify


def numeric(g):
    # Use independent Cartesian geometry and unrounded responses.
    _, a, b = verify.numeric(g, True)
    radius = sin(radians(float(g)))
    if not g:
        return np.repeat((b/a), 3, axis=1)

    _, left, right = verify.numeric(g, False)
    rings = verify.ring(g)
    xy = np.array([tuple(product(x, y)) for x, y, _ in verify.boxes(g)])
    assert xy.shape == (132, 4, 2)
    ring = np.array([p[:2] for p in rings[1:]])
    ix = [np.argmax(u) for u in (*ring.T, *(-ring.T))]

    def limits(grid, circle, select):
        radial = (1./circle)[:, 1:][:, ix]
        dx, dy = (radial[:, :2]-radial[:, 2:]).T/(2*ring[ix[0], 0])
        # The sign of each slope decides which corner is active.
        values = 1./grid
        residual = select([values - dx[:, None]*xy[:, j, 0] - dy[:, None]*xy[:, j, 1]
                           for j in range(4)], axis=0)
        intercept = select(residual, axis=1)
        shift = radius*np.hypot(dx, dy)*(1 if select is np.max else -1)
        flat = select(values, axis=1)
        tighten = np.minimum if select is np.max else np.maximum
        out = np.column_stack([tighten(flat, intercept+cap*shift)
                                for cap in (0., .1, 1.)])
        np.testing.assert_allclose(out[:, -1], flat, rtol=0, atol=1e-12)
        assert np.all(out <= flat[:, None] if select is np.max else out >= flat[:, None])
        return out

    high = limits(a, left[:-1], np.max)
    low = limits(b, right[1:], np.min)
    assert low.shape == high.shape == (2048, 3)
    assert np.all(low > 0) and np.all(high > 0)
    return high/low
