"""Construct five-lamp collisions with independently tilted diagonal normals."""
from fractions import Fraction as Q
from pathlib import Path
import runpy
from math import sqrt
import numpy as np
from ring_gap import power,ratio,threshold


def signals(l,h,sharp):
    """Each row encloses +x, -x and the vertical lamp at common gain one."""
    assert 0<=l<=h<=Q(1,10)
    a,b = (21,2) if sharp else (32,9)
    z = power(1-h*h,1,2)[0],power(1-l*l,1,2)[1]
    tilt = power(l*l/2,1,2)[0],power(h*h/2,1,2)[1]
    v = power(Q(10),1,2)
    def edge(i):
        row = []
        for side in (tilt[i],-tilt[1-i],None):
            beam = z[i] if side is None else (4*z[i]+3*side)/5
            half = z[i] if side is None else (3*z[i]+side)/v[1-i]
            assert beam>0 and half>0
            row.append(beam*(Q(3,10)+power(half,a,b)[i]/2))
        return row
    return edge(0),edge(1)


def contrast(rows):
    return tuple(rows[i][0]/rows[1-i][1] for i in (0,1))


def sign(t,target):
    lower,upper = contrast(signals(t,t,True))
    assert upper<target[0] or lower>target[1]
    return -1 if upper<target[0] else 1


def solve(u):
    rough = signals(u,u,False)
    target = contrast(rough)
    l,h = Q(0),Q(1,10)
    if sign(l,target)==sign(h,target):
        return None
    for _ in range(53):
        mid = (l+h)/2
        if sign(mid,target)<0:
            l = mid
        else:
            h = mid
    assert sign(l,target)<0<sign(h,target) and h-l<Q(1,10**16)
    sharp = signals(l,h,True)
    # Component ratios are smooth-site readings divided by rough-site readings.
    bounds = [[x/y for x,y in zip(sharp[i],rough[1-i])] for i in (0,1)]
    rmin = tuple(map(min,bounds))
    rmax = tuple(map(max,bounds))
    e = threshold(rmin,rmax)
    assert 0<e[1]-e[0]<Q(1,10**12)
    return l,h,e


def vector(shader,length,r):
    d = float(length)
    z = sqrt(1-d*d)
    material = np.array([[d/sqrt(2),d/sqrt(2),z,r]])
    return np.append(shader(material)[0],z*(.3+.5*z**(2/r**2-2)))


def check(shader):
    lower = threshold(ratio(True,21,2),ratio(False,32,9))
    flat = threshold(ratio(False,21,2),ratio(False,32,9))
    best = flat
    print('rough smooth gain threshold beats-flat')
    for u in map(Q,('0.025','0.05','0.075','0.1')):
        result = solve(u)
        if result is None:
            print(u,'no solution')
            continue
        l,h,e = result
        assert e[0]>lower[1] and (e[1]<flat[0] or e[0]>flat[1])
        d = (l+h)/2
        a,b = vector(shader,d,.4),vector(shader,u,.6)
        ratios = a/b
        assert np.ptp(ratios[:4])<1e-12
        gain = sqrt(min(ratios)*max(ratios))
        # Relative changes of equal magnitude and opposite sign per reading.
        changes = (gain*b-a)/(gain*b+a)
        assert abs(max(abs(changes))-float(sum(e)/2))<1e-12
        np.testing.assert_allclose(a*(1+changes),gain*b*(1-changes),atol=1e-11,rtol=0)
        print('%.3f %.12f %.12f %.12f'%(float(u),float(d),gain,float(sum(e)/2)),e[1]<flat[0])
        if e[1]<best[0]:
            best = e
        else:
            assert e[0]>best[1]
    print('remaining %.12f %.12f'%(float(lower[0]),float(best[1])))


if __name__=='__main__':
    check(runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))['shade'])
