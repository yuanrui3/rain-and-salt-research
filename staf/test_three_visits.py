"""Exact four-lamp calibration at three visits on invented data."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

from test_two_visits import cross, direct_rank, dot, rows


def det(m):
    x,y,z = m
    return dot(x,cross(y,z))


def cofactors(m):
    assert len(m) == 4
    out = [(-1)**i * det(m[:i]+m[i+1:]) for i in range(4)]
    assert all(dot(out,col)==0 for col in zip(*m))
    return out


def infer(p,y):
    left, right = cofactors(p), cofactors(y)
    if 0 in left or 0 in right:
        return None
    gs = [F(u,v) for u,v in zip(left,right)]
    gs = [x/gs[0] for x in gs]
    if min(gs) <= 0:
        return None
    variables = []
    for col in zip(*y):
        b = [x/g for x,g in zip(col,gs)]
        # Solve the first three equations. The fourth must agree.
        columns = list(zip(*p[:3]))
        v = tuple(F(det(columns[:j]+[b[:3]]+columns[j+1:]),det(p[:3])) for j in range(3))
        assert [dot(row,v) for row in p] == b
        variables.append(v)
    return gs,variables


def read(p,visits,gains):
    return [[g*dot(row,v) for v in visits] for g,row in zip(gains,p,strict=True)]


def rank_check(p,visits):
    a,b,c = visits
    eqs = [tuple(row)+(0,0,0) for row in rows(p,a,b)]
    eqs += [row[:3]+(0,0,0)+row[3:] for row in rows(p,a,c)]
    return direct_rank(eqs)


def independent_check(p,y,fit):
    # Directly eliminate gains using only the three scalar readings.
    # This also applies when the measurements have been altered.
    gains,vs = fit
    assert read(p,vs,gains) == y
    z = [0]*3
    system = []
    for ray,(s,t,u) in zip(p,y,strict=True):
        common = [-s*x for x in ray]
        system.append([t*x for x in ray]+common+z)
        system.append([u*x for x in ray]+z+common)
    assert direct_rank(system) == 8
    assert all(dot(row,sum(vs,())) == 0 for row in system)


def near_repeat(lamps,gains,a,b,c):
    u,w = (-2,2,2),(-1,3,3)
    relative = [F(dot(p,a),dot(p,u)) for p in lamps]
    other = [g*r for g,r in zip(gains,relative,strict=True)]
    slopes = [abs(r-1)*F(dot(p,c),dot(p,a)) for p,r in zip(lamps,relative,strict=True)]
    assert max(slopes) == F(13,18)
    for q in (10,100,1000,10**6):
        first = [a,b,tuple(x+F(y,q) for x,y in zip(a,c))]
        alt = [u,w,tuple(x+F(y,q) for x,y in zip(u,c))]
        assert det(first) == F(det([a,b,c]),q)
        measured = read(lamps,first,gains)
        second = read(lamps,alt,other)
        errors = []
        for left,right in zip(measured,second,strict=True):
            assert left[:2] == right[:2]
            errors.append(abs(left[2]-right[2])/left[2])
        assert 0 < max(errors) < F(13,18*q)
        for ids in combinations(range(6),4):
            p = [lamps[i] for i in ids]
            for data,g in ((measured,gains),(second,other)):
                gs,_ = infer(p,[data[i] for i in ids])
                assert gs == [F(g[i],g[ids[0]]) for i in ids]


def test():
    lamps = [(x,s*y,z) for x,y,z in [(-3,4,5),(-4,3,5),(-5,12,13)] for s in (-1,1)]
    # Unequal, stable gains. The four training lamps alone set the scale.
    gains = (2,3,5,7,11,13)
    a,b,c = (-2,0,2),(-2,1,2),(0,0,1)
    assert det((a,b,c)) != 0
    near_repeat(lamps,gains,a,b,c)
    fits = failed = 0
    for ids in combinations(range(6),4):
        p = [lamps[i] for i in ids]
        g = [gains[i] for i in ids]
        y = read(p,[a,b,c],g)
        assert all(v>0 for row in y for v in row)
        assert direct_rank(rows(p,a,b)) == 4
        assert rank_check(p,[a,b,c]) == 8
        gs,vectors = infer(p,y)
        independent_check(p,y,(gs,vectors))
        assert gs == [F(x,g[0]) for x in g]
        assert vectors == [tuple(g[0]*x for x in v) for v in (a,b,c)]
        for i in set(range(6))-set(ids):
            ray = lamps[i]
            predicted = [dot(ray,v) for v in vectors]
            observed, = read([ray],[a,b,c],[gains[i]])
            assert all(predicted[j]*observed[0] == observed[j]*predicted[0] for j in (1,2))
        for redundant in (a,b,tuple(x+y for x,y in zip(a,b))):
            assert infer(p,read(p,[a,b,redundant],g)) is None
            assert rank_check(p,[a,b,redundant]) < 8
        corrupt = [row[:] for row in y]
        corrupt[-1][-1] += 1
        # A changed reading can still give a perfect four-lamp fit.
        wrong = infer(p,corrupt)
        assert wrong and wrong[1] != vectors
        independent_check(p,corrupt,wrong)
        fits += 1
        for i in set(range(6))-set(ids):
            ray = lamps[i]
            pred = [dot(ray,v) for v in wrong[1]]
            assert min(pred) > 0
            assert pred[1]*dot(ray,a) == dot(ray,b)*pred[0]
            assert pred[2]*dot(ray,a) != dot(ray,c)*pred[0]
            failed += 1
    assert (fits,failed) == (15,30)
    degenerate = [(0,0,1),(0,1,1),(0,2,1),(-1,0,1)]
    assert infer(degenerate,read(degenerate,[a,b,c],gains[:4])) is None
    text = Path(__file__).with_name('ThreeVisits.md').read_text()
    for phrase in ('All 15 fits','All 60 withheld ratios','None of the 45 fits',
                   'All 30 third-to-first ratios fail','13/18','below 0.073%',
                   'no detection threshold','highest-indexed lamp'):
        assert phrase in text
    print('PASS 15 fits, 60 withheld ratios, 45 redundant visits and 30 detected errors')


if __name__ == '__main__':
    test()
