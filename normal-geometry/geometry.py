"""Pointwise checks and equally weighted reduction for Plan.md."""
import numpy as np

TOL = 1e-12


def close(x, y, tol=TOL):
    np.testing.assert_allclose(x, y, atol=tol, rtol=0, equal_nan=False)


def dot(x, y):
    return (x*y).sum(axis=-1, keepdims=True)


def length(x):
    return np.linalg.norm(x, axis=-1, keepdims=True)


def pair(u, v, rotation):
    total = length(u+v)
    assert np.all(total > 0)
    mid = (u+v)/total
    chord = u-v
    h = length(chord)
    angle = (np.arctan2(length(np.cross(u, v)), dot(u, v)) if rotation
             else 2*np.arctan2(h, total))
    arc = chord*np.divide(angle, h, out=np.zeros_like(h), where=h > 0)
    close(dot(mid, chord), 0.)
    close(dot(mid, arc), 0.)
    close(length(arc), angle)
    return mid, chord, arc


def distances(field, rotation):
    assert field.shape[1:] == (4, 16, 3) and np.isfinite(field).all()
    assert (field[..., 2] > 0).all()
    close(length(field), 1.)
    u, v, w, z = np.moveaxis(field, 1, 0)
    p, x, X = pair(u, v, rotation)
    q, y, Y = pair(w, z, rotation)
    den = 1+dot(p, q)
    scale = 1-np.maximum(dot(x, x), dot(y, y))/4
    assert (den > 0).all() and (scale > 0).all()

    def carry(t):
        if rotation:
            k = np.cross(p, q)
            step = np.cross(k, t)
            r = t+step+np.cross(k, step)/den
        else:
            r = t-dot(t, q)*(p+q)/den
        close(length(r), length(t))
        close(dot(r, q), 0.)
        return r

    e, c, a = length(x-y), length(carry(x)-y), length(carry(X)-Y)
    correction = -2*dot(x, q)*dot(y, p)/den
    close(e**2-c**2, correction)
    low = np.maximum(0., e**2-abs(correction))
    high = (e**2+abs(correction))/scale
    assert (low <= a**2+TOL).all() and (a**2 <= high+TOL).all()
    assert (c**2 <= a**2+TOL).all() and (a**2 <= c**2/scale+TOL).all()
    return np.concatenate((e, c, a, np.sqrt(low), np.sqrt(high)), axis=-1)


def reduce_sites(values, omit):
    assert values.shape == (164, 16, 5)
    data = np.delete(values, 30, axis=0) if omit else values
    return np.sqrt(np.mean(data**2, axis=(0, 1)))


def decisions(main, both):
    changes = both[:3]-main[:3]
    order = ''.join('+' if d > TOL else '-' if d < -TOL else '=' for d in changes)
    cert = ('+' if both[3]-main[4] > TOL else
            '-' if main[3]-both[4] > TOL else '?')
    assert cert == '?' or cert == order[2]
    return order, cert
