"""Invented curves and coefficients only. No archived measurements."""
from fractions import Fraction as Q
from math import sin,cos,hypot,tanh,sqrt
from unittest.mock import patch
import continuation as study
from continue_surface import sincos, clamp, shader
from enclose import S, box, span


def centre(b):
    return (b.lo+b.hi)/(2*S)


def normal(z):
    f = 1.38-.73*tanh(-.3+1.8*z)**2
    a,b = [max(-1.5,min(1.5,d*f))*.14*z for d in (.3,-1.8)]
    return [v/hypot(a,b,1) for v in (a,b,1)]


def test():
    for x in [Q(-128),Q(-1,9),Q(0),Q(7,5),Q(121)]:
        s,c = sincos(x)
        for v,k in ((s,sin(x)),(c,cos(x))):
            assert abs(centre(v)-k) < 1e-11 and v.hi-v.lo < S//10**10
    assert clamp(span(1,2),box(3))[1].lo == 0
    assert clamp(span(-3,-2),box(-3))[1].lo == 0
    for i in range(10):
        z = Q(i,10)
        n,dn = shader(tuple(map(box,('-.3','.3','-1.8'))),box(z))
        h = 1e-5
        for k in range(3):
            assert abs(centre(n[k])-normal(float(z))[k]) < 1e-11
            ref = (normal(float(z)+h)[k]-normal(float(z)-h)[k])/(2*h)
            assert abs(centre(dn[k])-ref) < 1e-8

    full = ((Q(0),Q(1)),)
    pair = ((Q(0),Q(0)),(Q(1),Q(1)))
    assert study.control(pair) == 0 and study.control(full) == Q(1,2)
    gap = ((Q(0),Q(1,4)),(Q(3,4),Q(1)))
    assert study.control(gap) == Q(1,4)
    def curve(event,t,end):
        return box(2*t),box(8*t*(1-t))
    with patch.object(study,'field',curve), patch.object(
            study,'pieces',return_value=([(0,1)],{(0,0):-1})):
        assert study.decide('toy',full)[:2] == ('no','no')
        assert study.decide('toy',pair)[:2] == ('yes','no')
        r,c = study.distances('toy',full)
        assert abs(centre(r)-1/sqrt(221)) < 1e-15
        assert abs(centre(c)-sqrt(5/221)) < 1e-15
        assert study.compare(r,c) == 'larger'
        assert study.compare(r,r) == 'within'
    with patch.object(study,'field',lambda e,t,b:(box(t),)), patch.object(
            study,'pieces',return_value=([(0,1)],{(0,0):-1})):
        assert study.decide('toy',full)[:2] == ('?','?')
    print('PASS trigonometry, clamped normal, control, gaps and unresolved cases')


if __name__ == '__main__':
    test()
