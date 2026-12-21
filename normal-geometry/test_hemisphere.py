"""Analytic controls and separate integration over invented lamp directions."""
import math
import numpy as np
from hemisphere import moment, squared


def half_space(normals, h):
    z, weights = np.polynomial.legendre.leggauss(144)
    z = .5*(z+1)[:, None]
    az = 2*math.pi*(np.arange(1536)+.31)/1536
    a = np.cross(h, (1, 2, 3))
    a /= np.linalg.norm(a)
    b = np.cross(h, a)
    radius = np.sqrt(1-z*z)
    lights = ((radius*np.cos(az))[..., None]*a
              +(radius*np.sin(az))[..., None]*b+z[..., None]*h)
    response = np.maximum(0, lights @ normals.T)
    products = np.einsum('zai,zaj,z->ij', response, response, weights)/(2*len(az))
    contrast = response @ np.array([1, -1, -1, 1])
    return products, weights @ (contrast**2).mean(axis=1)/2


def check():
    x, y, z = np.eye(3)
    close = lambda a, b: math.isclose(a, b, rel_tol=0, abs_tol=2e-14)
    assert close(moment(z, z, z), 1/3)
    assert close(moment(x, x, z), 1/6)
    assert close(moment(x, y, z), 1/(6*math.pi))
    assert close(moment(z, x, z), 1/(3*math.pi))
    assert moment(x, -x, z) == moment(x, -z, z) == 0
    assert close(squared([x, y, x, y], z), 0)
    # Equal signed chords in a fixed frame, on opposite sides of the pole.
    p = np.array([[.6, .48, .64], [-.6, .48, .64],
                  [.6, -.48, .64], [-.6, -.48, .64]])
    assert np.linalg.norm(p[0]-p[1]-p[2]+p[3]) == 0
    assert f'{squared(p, z):.6f}' == '0.084560'
    direct = np.maximum(0, p @ np.array([.6, .8, 0]))
    np.testing.assert_allclose(direct, [.744, .024, 0, 0], atol=1e-15, rtol=0)
    try:
        moment(z, (1e-12, 0, 1), z)
    except ValueError:
        pass
    else:
        raise AssertionError('nearly coincident walls accepted')
    rng = np.random.default_rng(713)
    for k in range(10):
        data = rng.normal(size=(5, 3))
        data /= np.linalg.norm(data, axis=1)[:, None]
        normals, h = (p, z) if k == 0 else (data[:4], data[4])
        reference, total = half_space(normals, h)
        for i, u in enumerate(normals):
            for j, v in enumerate(normals):
                avg = moment(u, v, h)
                assert close(avg, moment(u, v, h, bisectors=True))
                assert abs(avg-reference[i, j]) < 2e-6
                angle = math.acos(np.clip(u@v, -1., 1.))
                full = (math.sin(angle)+(math.pi-angle)*math.cos(angle))/(6*math.pi)
                assert close((avg+moment(u, v, -h))/2, full)
        assert abs(squared(normals, h)-total) < 5e-6
    print('PASS 160 hemisphere moments, complementary hemispheres and 10 squared contrasts')


if __name__ == '__main__':
    check()
