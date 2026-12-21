"""Closed forms, cancellations and numerical checks without fitted inputs."""
from decimal import Decimal as D, localcontext
import math
import numpy as np

from decimal_angles import angle, circle
from lamp_decimal import bisectors, projection, direction, kernel, interaction
from test_hemisphere import half_space


def angles():
    pi_text = D('3.14159265358979323846264338327950288419716939937510582097494459230781640628620899')
    for prec in (52, 72):
        with localcontext() as ctx:
            ctx.prec = prec
            tol = D(10)**(2-prec)
            pi = circle(prec)
            assert abs(pi-pi_text) < tol
            for y, x, ratio in ((D(1), D(0), pi/2), (D(1), D(-1), 3*pi/4),
                                (D(3).sqrt(), D(1), pi/3), (D(0), D(-1), pi)):
                assert abs(angle(y, x)-ratio) < tol
            tiny = D('1e-20')
            assert abs(angle(tiny, D(1))-(tiny-tiny**3/3)) < tol
            x, y, z = [direction(prec, tuple(a)) for a in np.eye(3)]
            for method in (projection, bisectors):
                for a, b, want in ((z, z, D(1)/3), (x, x, D(1)/6), (x, y, 1/(6*pi)),
                                   (x, z, 1/(3*pi)), (x, tuple(-v for v in x), D(0))):
                    assert abs(kernel(a, b, z, method)-want) < tol


def compare(data, h=(0., 0., 1.)):
    a, b = interaction(data, projection, 52, h)
    c, d = interaction(data, bisectors, 52, h)
    e, f = interaction(data, projection, 72, h)
    assert abs(a-c) < D('1e-45') and abs(a-e) < D('1e-45')
    assert b == d and abs(b-f) < D('1e-45')
    assert a >= -D('1e-45')
    return a, b


def main():
    angles()
    p = np.array([[.6, .48, .64], [-.6, .48, .64],
                  [.6, -.48, .64], [-.6, -.48, .64]])
    a, b = compare(p)
    assert b == 0 and f'{a:.6f}' == '0.084560'
    assert compare(p[[0, 1, 0, 1]]) == (0, 0)
    assert compare(p[[0, 0, 1, 1]]) == (0, 0)
    x, y, z = np.eye(3)
    for exponent in (4, 8, 12, 16, 19):
        step = 10.**(-exponent)
        # K(n,n)+K(z,z)-2K(n,z) has leading term step squared / 3.
        a, b = compare([z+step*x, z, y, y])
        assert a > 0 and abs(3*a/b-1) < D(str(2*step+1e-11))
        close = p[0]+step*y
        compare([p[0], close, p[2], p[3]])
        compare([z, x, x+step*y, z+step*x])
    rng = np.random.default_rng(713)
    for _ in range(10):
        data = rng.normal(size=(5, 3))
        data /= np.linalg.norm(data, axis=1)[:, None]
        normals, h = data[:4], data[4]
        result, _ = compare(normals, h)
        _, target = half_space(normals, h)
        assert abs(float(result)-target) < 5e-6
        other, _ = compare(normals, -h)
        assert math.isfinite(float(other))
    print('PASS two decimal kernels, analytic axes, near coincidence, exact cancellations and quadrature')


if __name__ == '__main__':
    main()
