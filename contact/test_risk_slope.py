"""Verify slope constants and the comparison boundary without reading outcomes."""
from fractions import Fraction as Q
from itertools import product
from math import cosh, exp, sinh, tanh

from risk_slope import compare


def upper(x, n=16):
    # Keep terms 0..n exactly. From term n+1 onward, the adjacent term
    # ratio is at most x/(n+2). Sum a geometric majorant from term n+1.
    assert isinstance(x, Q) and 0 <= x < n+2
    total = term = Q(1)
    for k in range(1, n+1):
        term *= x/k
        total += term
    return total + term*x/(n+1)/(1-x/(n+2))


def verify_path():
    from reference import POINTS, inside, thickness
    counts = [0, 0]
    for x,y in POINTS:
        if y < 0 or not inside(x,y):
            continue
        side = int(x > 0)
        counts[side] += 1
        z = Q(thickness(x,y,8,False))
        d = Q(thickness(x,y,8,True)) - z
        loss = Q(8+side,256)
        assert Q(9,5)*d == (Q('0.45'), Q('0.9'))[side]
        assert 0 < z-loss < z <= Q(1,4)
    assert counts == [24,19]


def test():
    verify_path()
    # Independent upper bound from exp(-x/n) >= 1-x/n.
    for x,cap in [('0.127','1.14'), ('0.9','2.5'), ('1.8','6.1')]:
        assert (1-Q(x)/1024)**(-1024) < Q(cap)
    span = Q(9,5)*9/256
    assert 2*span < Q('0.127')
    assert upper(Q('0.127')) < Q('1.14')
    for h, cap in [(Q('0.45'),Q('2.5')), (Q('0.9'),Q('6.1'))]:
        assert upper(2*h) < cap
        assert Q('0.1') + 2*h/(cap-1) > Q('0.45')
    assert Q('1.14')*(1+Q('0.127')/Q('0.45')) < Q(3,2)
    assert upper(Q(0)) == 1

    # Test the addition formula and both logarithmic derivatives over
    # invented phases, independently of the surface or its measured slopes.
    for phase, q, h in product(range(-4,5), (0, .1, .3, .45), (.45,.9)):
        a, b = tanh(phase+q), tanh(phase+q+h)
        c, v = b-a, 1-b*b
        assert abs(c/v - sinh(h)*cosh(phase+q+h)/cosh(phase+q)) < 1e-9
        assert c/v <= (exp(2*h)-1)/2
        assert abs(((1-b*b)-(1-a*a))/c + a+b) < 1e-9
        qh = phase+q+h
        dv = -2*sinh(qh)/cosh(qh)**3
        assert abs(dv/v+2*b) < 1e-9
        assert abs(a+q*(1-a*a)+b+q*(1-b*b)) <= 2
        assert 1-q*(a+b)+h*v/c > .45

    assert compare(0,0) == 'unresolved'
    assert compare(Q(1,1000),0) == 'larger'
    assert compare(0,1) == 'smaller'
    assert compare(Q(2,3),1) == 'smaller'
    assert compare(1,Q(2,3)) == 'larger'
    assert compare(Q(2,3)+Q(1,10**12),1) == 'unresolved'
    for a,b in ((-1,0), (0,2)):
        try:
            compare(a,b)
        except ValueError:
            continue
        raise AssertionError('invalid diameter accepted')
    print('PASS rational constants, invented phases and exact boundary tests')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
