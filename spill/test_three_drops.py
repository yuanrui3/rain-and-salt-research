"""Five invented pairs. No input recovery, fitted predictors or storm observations."""
from fractions import Fraction as F
from itertools import product
from math import isqrt
from xml.etree import ElementTree as ET

from drops_figure import figure

from concavity import matrix, classify
from concavity_audit import verify
from hinge import bounds
from hinge_check import audit
from ranking import LO


def invented():
    h = F(63/255)
    assert all(F(j*63/255) == j*h for j in range(5))
    # Four cells per pair in order early wet, early dry, late wet, late dry.
    # A quadruple (i-1, i, j-1, j) gives increment i minus increment j.
    flat = (0,0,0,0)
    main, both = [], []
    def add(weight, first, second):
        for arm, ids in ((main,first),(both,second)):
            arm.append((tuple(v*h for v in ids),(weight,)*4))
    for i in (1,2,3):
        add(F(1),flat,(i-1,i,i,i+1))
    add(F(5,8),(0,1,3,4),flat)
    add(F(1,8),flat,(3,4,0,0))
    return h,(main,both)


def score(arm,g):
    def gap(row):
        levels,masks = row
        a,b,c,d = [F(9,100)+m*g(f) for f,m in zip(levels,masks,strict=True)]
        return (c-d)-(a-b)
    return sum(gap(row)**2 for row in arm)/len(arm)


def family():
    # Choose a rational c strictly inside the interval. No square roots
    # of floating point numbers enter the comparison.
    for count in range(1,65):
        n = 2*count+1
        scale = 16*n*n
        c = F(isqrt(scale**2//n)+1,scale)
        assert F(1,n) < c*c < F(1,n-1)
        b = c*c-F(1,n)
        assert 0 < b*b < (c*c-F(1,n))*F(8,3)**2
        h = F(1,n+1)
        def law(f):
            return F(9,50)*f + F(12,25*n)*sum(min(f,j*h) for j in range(1,n+1))
        values = {i*h:law(i*h) for i in range(n+2)}
        first,second = [],[]
        flat = (F(0),)*4
        for i in range(1,n+1):
            first.append((flat,(F(1),)*4))
            second.append((((i-1)*h,i*h,i*h,(i+1)*h),(F(1),)*4))
        first.extend([((F(0),h,n*h,F(1)),(c,)*4),(flat,(b,)*4)])
        second.extend([(flat,(c,)*4),((n*h,F(1),F(0),F(0)),(b,)*4)])
        actual = score(second,values.get)-score(first,values.get)
        assert (n+2)*actual/h**2 == (F(1,n)-c*c)*F(12,25)**2 + b*b*F(9,50)**2 < 0


def diagram():
    root = ET.fromstring(figure())
    ns = '{http://www.w3.org/2000/svg}'
    disk, point = root.findall(ns+'circle')
    assert disk.get('cx') == point.get('cx') and disk.get('cy') == point.get('cy')
    top = float(root.find(ns+'polygon').get('points').split()[0].split(',')[1])
    ratio = float(disk.get('r'))/(float(point.get('cy'))-top)
    # On a radius toward one vertex the masses are (1+2r,1-r,1-r)/3.
    def gap(r):
        weights = [(1+2*r)/3,(1-r)/3,(1-r)/3]
        return sum((.48*w)**2 for w in weights) - (.48*5/8)**2 + (.18/8)**2
    assert 0 < ratio < .5 and gap(ratio-1e-6) < 0 < gap(ratio+1e-6)


def check():
    h, rows = invented()
    knots,k = matrix(rows)
    assert knots == [0,h,2*h,3*h,4*h,1]
    result = classify(k)
    verify(rows,knots,k,result)
    lower,upper,method,cert = result
    assert lower[0] < 0 < upper[0] and method == 'unresolved' and cert is None
    intervals, extrema = bounds(*rows,audit(*rows))
    assert intervals == 5 and extrema[LO][0][0] > 0
    def law(f):
        return F(9,50)*f + F(4,25)*sum(min(f,i*h) for i in (1,2,3))
    slopes = [(law(i*h)-law((i-1)*h))/h for i in range(1,5)]
    assert slopes == [F(i,50) for i in (33,25,17,9)]
    actual = score(rows[1],law)-score(rows[0],law)
    assert actual == sum(k[i][j] for i,j in product((1,2,3),repeat=2))/9
    assert 5*actual/h**2 == -F(2031,160000)
    assert 5*upper[0]/h**2 == F(81,160000)
    print('PASS five constructed pairs, all single bends, all edges, interior reversal')


if __name__ == '__main__':
    diagram()
    family()
    check()
