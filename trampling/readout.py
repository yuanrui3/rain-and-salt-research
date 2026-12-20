"""Distances for deciding between two patterns under two candidate responses."""
from itertools import product
import numpy as np

TOL = 1e-12


def check_boxes(left, right, distance, matched=False):
    """Verify the threshold by intersecting closed observation intervals."""
    def touch(radius):
        for i, j in product(range(2), repeat=2):
            if matched and i != j:
                continue
            lower = np.maximum(left[i]-radius, right[j]-radius)
            upper = np.minimum(left[i]+radius, right[j]+radius)
            if np.all(lower <= upper + TOL):
                return True
        return False

    assert touch(distance/2)
    if distance/2 >= 1e-10:
        assert not touch(distance/2-1e-10)


def distances(values):
    """At one centre expect shape (2 functions, B/S/0/half/full, components)."""
    values = np.asarray(values, dtype=np.float64)
    if values.shape not in ((2, 5, 1), (2, 5, 3)) or not np.isfinite(values).all():
        raise ValueError('expected finite readings for two functions and five patterns')
    left, right = values[:, 0], values[:, 1]
    target = np.max(np.abs(left[:, None]-right[None, :]), axis=-1)
    matched, unknown = target.diagonal().min(), target.min()
    check_boxes(left, right, matched, True)
    check_boxes(left, right, unknown)
    joint = []
    for index in (2, 3, 4):
        standard = values[:, index]
        extra = np.max(np.abs(standard[:, None]-standard[None, :]), axis=-1)
        gap = np.maximum(target, extra).min()
        check_boxes(np.hstack([left, standard]), np.hstack([right, standard]), gap)
        assert unknown-TOL <= gap <= matched+TOL
        # Two functions imply just one possible cross-function standard gap.
        assert abs(gap - min(matched, max(unknown, extra[0, 1]))) <= TOL
        joint.append(gap)
    assert abs(joint[0]-unknown) <= TOL
    return np.array([matched, unknown, *joint])


def readings(evaluator, uv, shift):
    """Recompute every weighted observation by explicit replication."""
    second = uv + [shift, 0.]
    patterns = [(1., .5), (59/62, 55/62), (0., 0.), (.5, .5), (1., 1.)]
    outputs = []
    for a, b in patterns:
        weighted = (8*evaluator(uv, a) + evaluator(second, b))/9
        coords = np.vstack([uv]*8 + [second])
        frost = np.repeat([a, b], [8*len(uv), len(uv)])
        replicated = evaluator(coords, frost).reshape(9, len(uv), 4).mean(axis=0)
        np.testing.assert_allclose(weighted, replicated, atol=TOL, rtol=0, equal_nan=False)
        outputs.append(weighted)

    def pooled(a, b):
        x = (8*a+b)/9
        return (8*evaluator(uv, x) + evaluator(second, x))/9

    np.testing.assert_allclose(pooled(*patterns[0]), pooled(*patterns[1]),
                               atol=TOL, rtol=0, equal_nan=False)
    return np.stack(outputs, axis=1)


def compare(evaluators):
    """Supply the base, analytic and neural response functions by name."""
    uv = np.array(list(product((.125, .375, .625, .875), repeat=2)))
    for shift in (0., 1/64):
        base = readings(evaluators['base'], uv, shift)
        np.testing.assert_allclose(base[:, 0], base[:, 1], atol=TOL, rtol=0, equal_nan=False)
        values = np.stack([readings(evaluators[name], uv, shift)
                           for name in ('reference', 'neural')])
        for channel, columns in [('roughness', slice(3, 4)), ('normal', slice(0, 3))]:
            yield shift, channel, np.stack([distances(values[:, j, :, columns])
                                            for j in range(len(uv))])
