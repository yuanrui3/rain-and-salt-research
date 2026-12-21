"""Bound the directional second moment without evaluating any polygon integral."""
import numpy as np


def bounds(normals):
    """All normals must be in the upper hemisphere. Last axes are (4,3)."""
    v = np.asarray(normals, dtype=np.float64)
    if v.shape[-2:] != (4, 3) or not np.isfinite(v).all() or (v[..., 2] <= 0).any():
        raise ValueError('expected four upward normals')
    v = v/np.linalg.norm(v, axis=-1, keepdims=True)
    s = np.linalg.norm(v[..., :2], axis=-1).max(axis=-1)
    a, b, c, d = np.moveaxis(v, -2, 0)
    delta = (a-b)-(c-d)

    def form(t, xy, z):
        return xy*(t[..., 0]**2+t[..., 1]**2)+z*t[..., 2]**2

    cap = form(delta, (1-s)**2*(2+s)/6, (1-s)*(1+s+s*s)/3)

    def belt(t):
        return np.sqrt(form(t, s*(3-s*s)/6, s**3/3))

    lim = np.minimum(belt(a-b)+belt(d-c), belt(a-c)+belt(d-b))
    return cap, cap+lim**2


def validate(normals, values):
    lower, upper = bounds(normals)
    value = np.asarray(values, dtype=np.float64)
    if value.shape != lower.shape or not np.isfinite(value).all():
        raise ValueError('incompatible scores')
    if ((lower-value > 1e-14) | (value-upper > 1e-14)).any():
        raise ArithmeticError('value outside cap and belt bounds')
