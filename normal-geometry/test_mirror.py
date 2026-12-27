"""A swap invisible even to keyed distances. See MirrorPlan.md."""
from math import sqrt
import numpy as np
from geometry import distances, close
from test_oblique import fixture, swap, a, b


def test():
    raw = fixture()
    raw[b[0], :2, b[1]] = raw[a[0], 1::-1, a[1]]
    raw[b[0], 2:, b[1]] = raw[a[0], 2:, a[1]] * (1, -1, 1)
    moved = swap(raw, [(a, b)])
    assert np.any(raw != moved, axis=-1).sum() == 4
    for rotation in (False, True):
        before = distances(raw, rotation)
        after = distances(moved, rotation)
        close(after, before)
        assert (abs(before[a]-before[b]) > 1e-12).all()

    lights = np.array([[0, 0, 13], [0, 5, 12], [0, -5, 12]])/13
    close(np.linalg.norm(lights, axis=1), 1.)

    def contrast(field):
        pairs = np.stack([field[r, 2:, j] for r, j in (a, b)])
        values = pairs @ lights.T
        assert values.min() > 0
        lit = np.maximum(values, 0)
        return lit[:, 0]-lit[:, 1]

    change = contrast(moved)-contrast(raw)
    close(change, np.array([[0, -1, 1], [0, 1, -1]])*(5*sqrt(3)/13))
    close(change.sum(axis=0), 0.)
    close(change[:, 1:].sum(axis=1), 0.)
    print('PASS invariant local scores and opposite directional responses')


if __name__ == '__main__':
    test()
