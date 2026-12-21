"""Reconstruct acceptable weights without solving a half-line intersection."""
from fractions import Fraction as F
from decimal import Decimal as D
from itertools import chain
from schedule import ARCHIVE, interval, margins, archive, other_checks


def contains(bounds, p):
    if bounds is None:
        return False
    a,b,l,r = bounds
    return a < p < b or (l and p == a) or (r and p == b)


def check_partition(lines, perturb):
    knots = {F(0), F(1)}
    for a,b in lines:
        x,y = a+100+perturb, b+100+perturb
        if x != y and x*y <= 0:
            knots.add(F(y,y-x))
    ordered = sorted(knots)
    result = interval(lines,perturb)
    if result:
        assert {result[0],result[1]} <= knots
    for p in chain(ordered, ((x+y)/2 for x,y in zip(ordered,ordered[1:]))):
        expected = all(p*a + (1-p)*b + perturb < -100 for a,b in lines)
        assert expected == contains(result,p), (lines,p,result)
    return len(ordered)*2-1


def controls():
    assert interval([(-100,-100)]) is None
    assert interval([(-101,-101)]) == (0,1,True,True)
    assert interval([(-100,-110)]) == (0,1,True,False)
    assert interval([(-110,-100)]) == (0,1,False,True)
    assert interval([(-110,-90),(-90,-110)]) is None
    assert interval([(-130,-90),(-90,-130)]) == (F(1,4),F(3,4),False,False)
    for lines in ([(-100,-100)], [(-101,-101)], [(-100,-110)], [(-110,-100)],
                  [(-110,-90),(-90,-110)], [(-130,-90),(-90,-130)]):
        for sign in (-1,0,1):
            check_partition(lines,sign)


def run():
    controls()
    raw = [s.split() for s in ARCHIVE.read_text().splitlines()]
    original = {(r[1],r[2]):list(map(D,r[3:])) for r in raw
                if r[0] == 'errors' and r[1] != 'method'}
    e,d,count,get = archive()
    for (method,t), values in original.items():
        if t == 'average':
            for a,b,v in zip(original[method,'early'],original[method,'late'],values,strict=True):
                assert abs((a+b)/2-v) <= D('1e-11')
    idx = (3,8,5,7)
    controls_by_name = ('main','scaled','coarse')
    lines = {m:list(margins(e,m).values()) for m in controls_by_name}
    fixed = {}
    for m in controls_by_name:
        fixed[m] = set(get('failed_against',m))-set(margins(e,m))
        assert set(other_checks(m,e,d,count)) == fixed[m]
    total = 0
    for sign in (-1,0,1):
        unit = sign * D('0.000000000005')
        groups = list(lines.values()) + [lines['main']+lines['scaled']]
        cells = [[pair] for pairs in lines.values() for pair in pairs]
        for group in groups + cells:
            total += check_partition(group,sign)
        individual = {(m,i):interval([lines[m][j]],sign)
                      for m in controls_by_name for j,i in enumerate(idx)}
        joint = [interval(group,sign) for group in groups]
        for k in range(1001):
            p = F(k,1000)
            w = D(k)/1000
            def score(method, column, bump):
                a = original[method,'early'][column]+bump
                b = original[method,'late'][column]+bump
                return w*a+(1-w)*b
            # One shared perturbation of the higher-weight estimate.
            high = {i:score('both',i,unit) for i in idx}
            win = []
            for m in controls_by_name:
                ok = []
                for i in idx:
                    better = high[i]+D('1e-9') < score(m,i,-unit)
                    assert better == contains(individual[m,i],p)
                    ok.append(better)
                win.append(all(ok))
            assert win+[win[0] and win[1]] == [contains(bounds,p) for bounds in joint]
    print('PASS six constructed cases,',total,'breakpoint and segment checks, 1001 weights at three rounding settings')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
