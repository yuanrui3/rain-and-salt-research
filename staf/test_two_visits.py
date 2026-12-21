"""Two visits under unknown stable lamp gains. Invented directions only."""
from fractions import Fraction as F
from itertools import combinations, product
from math import atan2, degrees, sqrt
from pathlib import Path
from xml.etree import ElementTree as ET

from active import rank, dot
from visit_figure import diagram


def lift(p):
    x,y,z = p
    return (x*x,y*y,z*z,x*y,x*z,y*z)


def cross(a,b):
    x,y,z = a
    u,v,w = b
    return (y*w-z*v,z*u-x*w,x*v-y*u)


def rows(points,a,b):
    return [tuple([dot(b,p)*x for x in p]+[-dot(a,p)*x for x in p]) for p in points]


def angle(a,b):
    assert dot(a,b) > 0
    return F(dot(a,b)**2, dot(a,a)*dot(b,b))


def direct_rank(data):
    # Independent rational row reduction, with row pivoting.
    mat = [list(map(F,row)) for row in data]
    n = 0
    for j in range(len(mat[0])):
        pivot = next((i for i in range(n,len(mat)) if mat[i][j]),None)
        if pivot is None:
            continue
        mat[n],mat[pivot] = mat[pivot],mat[n]
        scale = mat[n][j]
        mat[n] = [x/scale for x in mat[n]]
        for i in range(n+1,len(mat)):
            coef = mat[i][j]
            mat[i] = [x-coef*y for x,y in zip(mat[i],mat[n])]
        n += 1
    return n


def check(points,a,b):
    assert all(dot(p,a)>0 and dot(p,b)>0 for p in points)
    v = cross(a,b)
    assert any(v)
    m = rows(points,a,b)
    lifted = [lift(p) for p in (*points,v)]
    assert all(dot(row,a+b) == 0 for row in m)
    assert rank(m) == direct_rank(m) == rank(lifted)-1 == direct_rank(lifted)-1
    return rank(m)


def check_diagram(points,pairs):
    root = ET.fromstring(diagram())
    ns = '{http://www.w3.org/2000/svg}'
    circle,*markers = root.findall(ns+'circle')
    x,y,r = [float(circle.get(k)) for k in ('cx','cy','r')]
    def project(v):
        a,b,c = v
        return x+r*a/c,y-r*b/c
    measured = sorted((float(v.get('cx')),float(v.get('cy'))) for v in markers)
    for raw,depicted in zip(sorted(map(project,points)),measured,strict=True):
        assert max(abs(a-b) for a,b in zip(raw,depicted)) < 1e-4
    paper = Path(__file__).with_name('TwoVisits.md').read_text()
    labels = [e.text for e in root.findall(ns+'text')]
    for (a,b),diamond in zip(pairs,root.findall(ns+'polygon'),strict=True):
        d = cross(a,b)
        vertices = [tuple(map(float,pt.split(','))) for pt in diamond.get('points').split()]
        assert tuple(sum(v)/4 for v in zip(*vertices)) == project(d)
        theta = degrees(atan2(sqrt(dot(d,d)),dot(a,b)))
        label = f'{theta:.2f}°'
        assert label in paper and label in labels
    assert '8/9 to 49/57' in paper and 'below 0.000042' in paper


def test():
    lamps = [(x,s*y,z) for x,y,z in [(-3,4,5),(-4,3,5),(-5,12,13)] for s in (-1,1)]
    a,b = (-2,0,2),(-2,1,2)
    u,w = (-2,2,2),(-1,3,3)
    check_diagram(lamps,[(a,b),(u,w)])
    assert angle(a,b) == F(8,9) and angle(u,w) == F(49,57)
    for p in lamps:
        x,y,z = p
        assert x*x+y*y == z*z
        assert min(dot(p,v) for v in (a,b,u,w)) > 0
        gain = F(dot(a,p),dot(u,p))
        assert gain*dot(u,p) == dot(a,p) and gain*dot(w,p) == dot(b,p)
    for p in product(range(-2,3),repeat=3):
        x,y,z = p
        assert dot(b,p)*dot(u,p)-dot(a,p)*dot(w,p) == 2*(x*x+y*y-z*z)
    c,d = (0,0,1),(0,1,2)
    for group in combinations(lamps,5):
        assert rank(group) == 3
        assert rank(list(map(lift,group))) == 5
        assert check(group,a,b) == check(group,u,w) == 4
        assert check(group,c,d) == 5
        assert check((*group,(0,0,1)),a,b) == 5
    assert check(lamps,a,b) == 4
    assert rank(rows(lamps,a,tuple(2*x for x in a))) == 3
    assert check((*lamps,(0,0,1)),a,b) == 5
    for q in (10,100,1000,10**6):
        # Integer representative of (-3,4,5+1/q).
        p = (-3*q,4*q,5*q+1)
        assert check((*lamps,p),a,b) == 5
        gain = F(dot(a,p),dot(u,p))
        later = dot(p,b)
        gap = abs(later-gain*dot(w,p))/later
        assert gap == F(20*q+2,(24*q+2)*(20*q+2))
        if q == 1000:
            assert 0 < gap < F(42,10**6)
    print('PASS two indistinguishable pairs, six folds, axial lamp and four near-conic checks')


if __name__ == '__main__':
    test()
