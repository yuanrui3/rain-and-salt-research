"""Independently check all archived observations with the scalar material."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from pathlib import Path
from math import dist, isfinite, sqrt

from admissible_check import partition, direct
from check_position import specification, snapshots
import reference as ref

HERE = Path(__file__).resolve().parent


def scalar_material():
    sites = []
    for x,y in ref.POINTS:
        base = ref.thickness(x,y,8,False)
        hit = ref.thickness(x,y,8,True)
        sites.append((x,y,base,hit))

    @lru_cache(maxsize=512)
    def curve(t):
        values = []
        for x,y,base,hit in sites:
            if base == hit:
                values.append(0.)
                continue
            deduction = 0 if y < 0 else float((8*t if x<=0 else 9*(1-t))/256)
            values.append(ref.surface(x,y,hit-deduction)[3] - ref.surface(x,y,base-deduction)[3])
        return tuple(values)
    return curve


def verify(lines):
    table = snapshots()
    curve = scalar_material()
    archive = {}
    for raw in (HERE/'position.txt').read_text().splitlines():
        row = raw.split()
        if row[0] == 'case':
            archive[Q(row[1]),int(row[2]),row[3]] = row
    from admissible_report import evaluate, renderer
    replay = evaluate(renderer())
    seen = set()
    for line in lines:
        tag,e,x,mode,pieces,r,p,c,t,u = line.split()
        key = Q(e),int(x),mode
        assert tag == 'case' and key not in seen
        seen.add(key)
        row = archive[key]
        rows = list(specification(table,key[1],key[0],mode).values())
        possible = partition(rows,tuple(map(Q,row[11:])))
        assert possible == tuple(tuple(map(Q,chunk.split(':'))) for chunk in pieces.split(','))
        assert sorted(map(Q,row[9:11])) == [possible[0][0],possible[-1][1]]
        estimates = [float(v) for v in (r,p,c)]
        assert all(isfinite(v) for v in estimates)
        expected = direct(possible,curve)
        bands, raw, path, consistent, root, chosen = replay[key]
        assert bands == possible
        fresh = (raw,path,consistent)
        assert all(abs(a-b) <= 1e-10 for a,b in zip(fresh,expected[:3],strict=True))
        assert abs(float(root)-float(expected[3])) < 1e-8
        # An isolated endpoint tie can legitimately give two different parameters.
        for arg, value in ((Q(u),estimates[2]),(chosen,consistent)):
            prediction = curve(arg)
            score = max(dist(prediction,curve(z)) for z in
                        (possible[0][0],possible[-1][1])) / sqrt(len(prediction))
            assert abs(score-value) <= 1e-10
        assert 0 <= expected[0] <= expected[1]+1e-10
        assert expected[1] <= expected[2]+1e-10
        assert expected[1] <= 1.2*expected[0]+1e-10
        assert expected[2] <= 2*expected[0]+1e-10
        assert all(abs(a-b) <= 1e-10 for a,b in zip(estimates,expected[:3],strict=True))
        assert abs(float(t)-float(expected[3])) < 1e-8
        assert any(float(a)-1e-12 <= float(u) <= float(b)+1e-12 for a,b in possible)
        for i in (1,2):
            assert ((fresh[i]-fresh[i-1] > 1e-9) == (expected[i]-expected[i-1] > 1e-9))
            assert ((estimates[i]-estimates[i-1] > 1e-9)
                    == (expected[i]-expected[i-1] > 1e-9))
        assert (estimates[0] > 1e-10) == (expected[0] > 1e-10)
        assert (fresh[0] > 1e-10) == (expected[0] > 1e-10)
    assert seen == set(archive) == set(product((0,Q(1,4),1,4),range(-6,7),
                                              ('levels','final','change','moved','located')))
    print('PASS all intervals, independently optimized errors and resolution decisions')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    verify((HERE/'admissible.txt').read_text().splitlines())
