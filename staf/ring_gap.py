"""Enclose the continuous ratio extrema and exhibit a full flat collision."""
from fractions import Fraction as Q
from math import sqrt
from pathlib import Path
import runpy
import numpy as np
from ring_bands import CUTS,upper


def power(x,a,b):
    # Enclose x^(a/b) on a fixed denominator by integer comparisons.
    den = 10**24
    y = x**a
    target = y.numerator*den**b//y.denominator
    l,h = 0,den
    while h**b<=target:
        h *= 2
    while h-l>1:
        m = (l+h)//2
        if m**b<=target:
            l = m
        else:
            h = m
    lo,hi = Q(l,den),Q(h,den)
    assert lo**b<=y<hi**b
    return lo,hi


def ratio(axial,a,b):
    z = power(Q(99,100) if axial else Q(1),1,2)
    v = power(Q(10),1,2)
    def edge(i):
        total = 0
        for t in (1,-1,0,0):
            side = Q(t,10) if axial else Q(0)
            h = (3*z[i]+side)/v[1-i]
            total += (3*side+4*z[i])*(Q(3,10)+power(h,a,b)[i]/2)/5
        return total/(4*z[1-i]*(Q(3,10)+power(z[1-i],a,b)[1-i]/2))
    return edge(0),edge(1)


def threshold(high,low):
    def edge(i):
        f = power(low[i]/high[1-i],1,2)[i]
        return (f-1)/(f+1)
    return edge(0),edge(1)


def show(label,interval):
    low,high = interval
    assert 0<high-low<Q(1,10**16)
    assert round(low,12)==round(high,12)
    print(label,'%.12f'%float(round(low,12)))


def run(shader):
    smooth = ratio(True,21,2)
    flat = ratio(False,21,2)
    rough = ratio(False,32,9)
    for a,b in zip(CUTS[1:],CUTS[2:]):
        assert upper(a,b)<smooth[0]
    gap = threshold(smooth,rough)
    common = threshold(flat,rough)
    for name,value in zip(('axial','flat','rough','scalar','five-flat'),
                          (smooth,flat,rough,gap,common)):
        show(name,value)
    raw = np.array([[.1,0,sqrt(.99),.4],[0,0,1,.4],[0,0,1,.6]])
    ring = shader(raw)
    z,r = raw[:,2],raw[:,3]
    up = z*(.3+.5*z**(2/r**2-2))
    points = np.column_stack((ring,up))
    np.testing.assert_allclose(ring.mean(axis=1)/up,
                               [float(x[0]) for x in (smooth,flat,rough)],rtol=0,atol=1e-11)
    e = float(common[0])
    gain = (1-e)/(1+e)
    signs = np.array([1,1,1,1,-1])
    np.testing.assert_allclose(points[1]*(1+e*signs),points[2]*gain*(1-e*signs),
                               atol=1e-11,rtol=0)
    print('flat gain %.12f within five percent'%gain,common[1]<=Q(1,20))


if __name__=='__main__':
    run(runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))['shade'])
