"""All-origin scalar reconstruction under the fixed Inverse.md protocol."""
from itertools import product

import numpy as np


BOXES = ((2, 2), (2, 3), (3, 2), (3, 3))
SIDES = (6, 7, 12, 13)


def check(actual, expected):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-10, equal_nan=False)


def local(planes):
    a, b, c, d = planes
    return np.roll(4*a - 6*b - 6*c + 9*d, (2, 2), axis=(-2, -1))


def least_squares(planes):
    # Origin (i,j) reads sites (i+y,j+x), hence positive phase.
    n = planes.shape[-1]
    z = np.exp(2j*np.pi*np.arange(n)/n)
    def axis(m):
        return sum(z**i for i in range(m))/m
    h = np.stack([np.outer(axis(y), axis(x)) for y, x in BOXES])
    weights = h.conj()/np.sum(abs(h)**2, axis=0)
    # Extra dimensions between the box and image axes index test cases.
    spectrum = np.einsum('bij,b...ij->...ij', weights, np.fft.fft2(planes))
    image = np.fft.ifft2(spectrum)
    check(image.imag, 0)
    return image.real


def dense(n):
    # Enumerate cells directly without FFTs or array shifts.
    p = n*n
    forward = np.zeros((4*p, p))
    stencil = np.zeros((p, 4*p))
    for i, j in product(range(n), repeat=2):
        for plane, (height, width) in enumerate(BOXES):
            row = plane*p+i*n+j
            for dy, dx in product(range(height), range(width)):
                col = ((i+dy) % n)*n + (j+dx) % n
                forward[row, col] += 1/(width*height)
            dest = ((i+2) % n)*n + (j+2) % n
            stencil[dest, row] = (-1)**(width+height)*width*height
    u, s, vt = np.linalg.svd(forward, full_matrices=False)
    return forward, stencil, (vt.T/s) @ u.T, s


def verify(n):
    p = n*n
    c = np.cos(2*np.pi*np.arange(n)/n)
    power = (1+c)/2 + (1+2*c)**2/9
    forward, stencil, pinv, singular = dense(n)
    check(singular**2, np.sort(np.outer(power, power).ravel())[::-1])
    check(singular[0], 2)
    if singular[-1] < 1/9 - 1e-10:
        raise AssertionError('singular value below bound')
    if n % 2 == 0:
        check(singular[-1], 1/9)

    i, j = np.indices((n, n))
    phase = 2*np.pi*(n//2)/n
    probes = np.stack([np.ones((n, n)), np.eye(n)[0, :, None]*np.eye(n)[-1],
                       np.cos(phase*i), np.cos(phase*j), np.cos(phase*(i+j))])
    readings = (forward @ probes.reshape(-1, p).T).reshape(4, n, n, -1)
    readings = np.moveaxis(readings, -1, 1)
    # Send each unit measurement disturbance through both implementations.
    units = np.eye(4*p).reshape(4*p, 4, n, n).swapaxes(0, 1)
    for name, method, matrix, worst, std in (
            ('local', local, stencil, 13., 13.),
            ('global', least_squares, pinv, 1/power.min(), np.mean(1/power))):
        check(method(units).reshape(4*p, p).T, matrix)
        check(matrix @ forward, np.eye(p))
        check(method(readings), probes)
        check(np.linalg.svd(matrix, compute_uv=False)[0], worst)
        check(np.linalg.norm(matrix, axis=1), std)
        print('%d %s %.12f %.12f' % (n, name, worst, std))


if __name__ == '__main__':
    print('side inverse worst_gain site_std_gain')
    for side in SIDES:
        verify(side)
