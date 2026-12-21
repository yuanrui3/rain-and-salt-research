"""Exact quarter-time values and independent integration in the observed state."""
from fractions import Fraction as F
from math import cos, floor, gcd, pi, sin


def rational():
    q = F(1, 4)
    table = []
    for sign in (1, -1):
        def h(t):
            assert (4*t).denominator == 1
            return t+F(sign, 8)*(0, 1, 0, -1)[int(4*t) % 4]
        assert h(0) == 0 and h(2*q) == 2*q
        for k in range(-8, 9):
            for n in range(24):
                assert h(k*q+n)-h(k*q) == n
        table.append((h(q)+2*q, h(3*q)))
    assert table == [(F(7, 8), F(5, 8)), (F(5, 8), F(7, 8))]
    for a, b in table:
        assert (a > 3*q) != (b > 3*q)
        assert abs(a-b) == q
        assert abs(a-2*q-q) == F(1, 8)
    assert F(1, 16)+(1+pi/4)*F(15, 480) < F(1, 8)


def speed(x, sign):
    # Solve for phase at each derivative evaluation, without propagating phase.
    lo = floor(x)
    hi = lo+1
    for _ in range(51):
        u = (lo+hi)/2
        if u+sign*sin(2*pi*u)/8 < x:
            lo = u
        else:
            hi = u
    return 1+sign*pi*cos(2*pi*u)/4


def advance(x, duration, sign, steps):
    dt = duration/steps
    for _ in range(steps):
        a = speed(x, sign)
        b = speed(x+dt*a/2, sign)
        c = speed(x+dt*b/2, sign)
        d = speed(x+dt*c, sign)
        delta = dt*(a+2*b+2*c+d)/6
        assert 0 < delta < 2*dt
        x += delta
    return x


def numerical():
    for sign in (1, -1):
        for x in (-1.17, 0., .41):
            full = advance(x, 1, sign, 512)
            mid = advance(x, .35, sign, 179)
            end = advance(mid, .65, sign, 333)
            assert abs(full-(x+1)) < 1e-8 and abs(end-full) < 1e-8
        wet = advance(0., .25, sign, 128)
        dry_first = advance(.5, .25, sign, 128)
        assert abs((wet+.5)-dry_first-sign*.25) < 1e-8
        for dt in (-1/32, 1/32):
            probe = advance(0., .25+dt, sign, 160)
            assert sign*(probe-.25) > 1/16
        for x in (0., .5):
            y = x
            for _ in range(6):
                y = advance(y, .375, sign, 192)
            assert abs(y-2-advance(x, .25, sign, 128)) < 1e-8


def durations():
    for q in range(1, 49):
        for p in range(1, q+1):
            if gcd(p, q) != 1:
                continue
            residues = {(n*p) % q for n in range(1, q+1)}
            assert residues == set(range(q))
            assert any(4*r == q for r in residues) == (q % 4 == 0)
        # Start with phase pi/2 in the q-fold wave. Addition of
        # a quarter changes it by q right angles.
        shift = (1, 0, -1, 0)[q % 4]-1
        assert (shift != 0) == (q % 4 != 0)
        if q % 2:
            assert (0, 1, 0, -1)[q % 4] != 0


if __name__ == '__main__':
    rational()
    durations()
    numerical()
    print('PASS exact switched contrasts, scalar integration, subdivisions and timing margins')
