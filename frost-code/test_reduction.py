"""Deliberately distinguish axes, arms and channels before any storm comparison."""
import numpy as np
from drift import close, reduce, responses


def test():
    a = np.zeros((2, 164, 4, 16, 4))
    a[0, :, 1, :, 3] = 3
    a[1, :, 0, :, 1] = 2
    for method in (False, True):
        close(reduce(a, method), [[3, 0, -3], [0, 2, 2]])
    # Two sites in one row only. The vector norm must be taken before
    # averaging over sites, with zeros included in the denominator.
    a.fill(0)
    a[1, 30, 2, 7, :2] = (3, 4)
    a[1, 30, 3, 2, 0] = 12
    a[0, 81, 1, 15, 3] = -1
    expected = np.array([[1, 0, -1], [0, 13, 13]])/np.sqrt(164*16)
    close(responses(a)[1, 30, 1, 7], [3, 4, 0, 0])
    close(responses(a)[1, 30, 1, 2], [-12, 0, 0, 0])
    for method in (False, True):
        close(reduce(a, method), expected)
        close(reduce(a[:, :, [2, 3, 0, 1]], method), expected)
        close(reduce(a[:, :, [1, 0, 3, 2]], method), expected)
        b = a.copy()
        b[:, :, 0:2] = b[:, :, 2:4]
        close(reduce(b, method), 0.)
    print('PASS invented arm, channel, site and schedule identities')


if __name__ == '__main__':
    test()
