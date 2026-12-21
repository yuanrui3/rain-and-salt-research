"""Test geometry and coverage on invented data, without loading any streams."""
from math import pi, fsum
import numpy as np
from horizon import terms
from tilt import Gap, angles, collect, enclosure, search


def check():
    rng = np.random.default_rng(1873)
    def directions(count):
        a = rng.normal(size=(count, 3))
        return a/np.linalg.norm(a, axis=1, keepdims=True)
    def field():
        return directions(4), [1., -1., -1., 1.]
    pairs = [(field(), field()) for _ in range(5)]
    g = Gap(*collect(pairs))
    axes = directions(30)
    direct = [fsum(fsum(terms(*x, h))-fsum(terms(*y, h)) for x,y in pairs)/5
              for h in axes]
    np.testing.assert_allclose(g(axes), direct, rtol=0, atol=1e-14)
    t = np.linspace(0, pi/2, 33)
    np.testing.assert_allclose(g(angles(t,0)),g(angles(t,2*pi)),rtol=0,atol=1e-15)
    assert np.ptp(g(angles(0, t))) == 0
    # Directly check the coordinate curvatures at generic and exceptional axes.
    pole = np.array([[0.,0.,1.]])
    for sign in (-1,1):
        for b in np.eye(3):
            atom = Gap(0, sign*pole, [b])
            phi = rng.uniform(-pi, pi, len(t))
            delta = .0002
            centre = atom(angles(t, phi))
            for u,v,bound in ((delta, 0, 2), (0, delta, 3)):
                curvature = (atom(angles(t+u,phi+v))+atom(angles(t-u,phi-v))-2*centre)/delta**2
                assert np.max(abs(curvature)) < bound+1e-6
    for n in (16,64,512):
        step = pi/(2*n)
        a, b = rng.integers([0,0], [n,4*n], (200,2)).T
        u, v = rng.random((2,len(a)))
        actual = g(angles((a+u)*step,(b+v)*step))
        interpolated = sum(w*z*g(angles((a+i)*step,(b+j)*step))
                           for i,w in enumerate((1-u,u)) for j,z in enumerate((1-v,v)))
        assert np.max(abs(actual-interpolated)) <= enclosure(g.size,n)
    # One atom b along z has F_z = sin(t)cos(t)-t and maximum zero at the pole.
    win = list(search(Gap(-1e-4,pole,pole)))
    assert win[-1][-1] == 'win' and len(win) > 1
    assert win[0][1] == 1+16*64
    assert all(row[2] == -1e-4 and row[4] >= row[2] for row in win)
    assert win[-1][1] < 1+4*win[-1][0]**2
    assert list(search(Gap(1e-4,pole,pole)))[-1][-1] == 'witness'
    assert list(search(Gap(0,pole,pole)))[-1][-1] == 'unresolved'
    print('PASS collected matches direct, seam, pole, curvature, 600 cells, adaptive limits')


if __name__ == '__main__':
    check()
