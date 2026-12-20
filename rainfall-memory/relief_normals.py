"""Exact checks on surface area, normal filtering and a registered change."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
UP = (0, 0, 1)
X = (Q(3,5), 0, Q(4,5))
Y = (0, Q(3,5), Q(4,5))
W = (-Q(3,5), 0, Q(4,5))
STEEP = (Q(12,13), 0, Q(5,13))
NORMALS = (UP, X, Y, W, STEEP)


def dot(a, b):
    return sum((x*y for x,y in zip(a,b,strict=True)), Q(0))


def delta(a, b):
    return tuple(x-y for x,y in zip(a,b,strict=True))


def mean(rows):
    return tuple(sum(col, Q(0))/len(rows) for col in zip(*rows,strict=True))


def squared(v):
    return dot(v,v)


def area_terms(normals):
    # Equal projected areas. Normal direction is the area vector divided by area.
    area = [Q(1)/n[2] for n in normals]
    flux = mean([tuple(a*x for x in n) for a,n in zip(area,normals,strict=True)])
    return sum(area)/len(area), flux


def check_areas():
    assert all(squared(n)==1 and n[2]>0 for n in NORMALS)
    count = 0
    for normals in product(NORMALS,repeat=3):
        t, flux = area_terms(normals)
        assert flux[2] == 1
        assert 1 <= squared(flux) <= t*t
        assert (squared(flux)==t*t) == (len(set(normals))==1)
        for m in NORMALS:
            direct = sum(Q(1,n[2])*squared(delta(n,m)) for n in normals)/len(normals)
            assert direct == 2*(t-dot(m,flux))
            if m == UP:
                assert direct == 2*(t-1)
            count += 1
    # A plane and a symmetric ridge have the same total area.
    assert area_terms((X,X)) == (Q(5,4), (Q(3,4),0,1))
    assert area_terms((X,W)) == (Q(5,4), UP)
    # Equal slopes of opposite sign in children covering 1/5 and 4/5.
    # With flux norm sqrt(1+(9/20)^2), compare the optimal reduction by squaring.
    t, parent = area_terms((X,W,W,W,W))
    assert parent == (-Q(9,20), 0, 1) and t==Q(5,4)
    assert squared(parent) == Q(481,400) < t*t
    for m in NORMALS:
        child_cost = sum((2*(t-dot(m,area_terms((n,))[1]))*p
                          for n,p in ((X,Q(1,5)),(W,Q(4,5)))), Q(0))
        assert child_cost == 2*(t-dot(m,parent))
    # Unit-texel weights alone cannot replace the area weights.
    assert mean([X, UP]) != tuple(z/area_terms((X,UP))[0] for z in area_terms((X,UP))[1])
    return count


def check_pairs():
    count = 0
    for a,b,c,d in product(NORMALS, repeat=4):
        # Two fixed projected sites and two times. Try constant decoded normals.
        changes = [delta(c,a), delta(d,b)]
        first = delta(mean([c,d]), mean([a,b]))
        second = sum(map(squared,changes))/2
        assert first == mean(changes)
        for m in (UP,X):
            for n in (UP,Y):
                prediction = delta(n,m)
                direct = sum(squared(delta(y,prediction)) for y in changes)/2
                assert isinstance(direct,Q) and isinstance(second,Q)
                assert direct == second - 2*dot(prediction,first) + squared(prediction)
                count += 1
    # The same two normals at each time can move or remain fixed.
    before = (X,W)
    for after, expected in [(before,0),(before[::-1],Q(36,25))]:
        assert mean(before)==mean(after)
        assert area_terms(before)==area_terms(after)
        assert sum(squared(delta(v,u)) for u,v in zip(before,after))/2==expected
    return count


def check_report():
    # Read only the already published aggregate errors.
    lines = (HERE/'forecast.txt').read_text().splitlines()
    assert lines[0].split()[3:8] == 'library keep4 apply4 keep_recent apply_recent'.split()
    table = {r[1]:r for r in map(str.split,lines) if r[0]=='T'}
    assert table['all'][2]=='27'
    energy = lambda label: tuple(2*Q(t) for t in table[label][3:8])
    assert energy('all') == (Q(131,450), Q(677,1350), Q(4,45), Q(493,4050), Q(119,2025))
    assert [k for k in ('L','LS','SL') if energy(k)[2]>=energy(k)[0]] == ['SL']
    assert energy('SL')[0]==Q(29,300) and energy('SL')[2]==Q(287,2700)
    assert 'below_range T 0 0 1 0 0' in lines
    print('vertical baseline MAE', *energy('all'))


if __name__=='__main__':
    print('area checks',check_areas(),'paired checks',check_pairs())
    check_report()
