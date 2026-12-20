"""Independent checks of a tangent projection inequality on invented paths."""
from itertools import product
from math import cos, pi, sin
import numpy as np

from rate import primitive
from tangent_bound import integral


def run():
    up = np.array([0.,0.,1.])
    a = float(primitive(1.,3))
    naive = .16-1.6*a
    lower = .16-integral(1.6*up,0,a)
    endpoint = np.array([sin(a),0.,cos(a)])
    p = np.array([0.,0.,-.4])
    actual = 2*(endpoint-up)
    direct = np.sum((p-actual)**2)-np.sum(actual**2)
    assert abs(direct-lower)<1e-14 and naive<0<lower
    assert abs(integral(up,0,1e-9)/5e-19-1)<1e-12
    assert integral(up,.7,.7)==0
    assert integral([0,0,0],0,.1)==0
    count = 0
    for s in product((-1.,0.,2.), repeat=3):
        norm = np.linalg.norm(s)
        if not norm:
            continue
        # Project S onto the plane at the most favourable normal in the cap.
        # The smallest possible absolute dot product is clamped at zero.
        for lo,hi in ((0,.3),(.1,1.45),(1.13,pi/2)):
            n = 65536
            t = lo+(hi-lo)*(np.arange(n)+.5)/n
            dot = np.maximum(0,abs(s[2])*np.cos(t)-np.hypot(*s[:2])*np.sin(t))
            numerical = np.sqrt(np.maximum(0,norm**2-dot**2)).mean()*(hi-lo)
            exact = integral(s,lo,hi)
            assert abs(numerical-exact)<2e-10 and exact<=norm*(hi-lo)+1e-14
            count += 1
    rng = np.random.default_rng(404)
    for _ in range(128):
        knots = np.r_[0.,np.sort(rng.uniform(0,a,7)),a]
        n = up
        samples = [n]
        for step in np.diff(knots):
            tangent = np.cross(n,rng.normal(size=3))
            tangent /= np.linalg.norm(tangent)
            angle = step*rng.uniform(0,1)
            n = cos(angle)*n+sin(angle)*tangent
            assert abs(np.linalg.norm(n)-1)<1e-12
            samples.append(n)
        c = rng.normal(size=(9,3))
        delta = np.sum(c*(np.array(samples)-up))
        total = 0.
        for j in range(8):
            s = c[j+1:].sum(axis=0)
            bound = integral(s,knots[j],knots[j+1])
            assert abs(s @ (samples[j+1]-samples[j]))<=bound+1e-12
            total += bound
        assert abs(delta)<=total+1e-12
    print(f'Invented vertical case: Euclidean {naive:.9f}, tangent {lower:.9f}')
    print('PASS',count,'integrals, 128 curves and 1024 interval checks')


if __name__ == '__main__':
    run()
