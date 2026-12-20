"""Compute the three decision errors at each archived observation."""
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path
from math import isfinite

import numpy as np
from admissible import compatible, solve
from compare import f
from position import reports, ERRORS, MODES, CENTRES
import reference as ref

TOL = 1e-10
HERE = Path(__file__).resolve().parent


def renderer():
    start = np.array([f.replay(False,branch,8,1)[0] for branch in (False,True)])
    np.testing.assert_array_equal(f.XY,ref.POINTS)

    @lru_cache(maxsize=512)
    def curve(t):
        loss = np.where(f.X <= 0,8*float(t),9*float(1-t))*(f.Y >= 0)/256
        off,on = [f.evaluate(f.UV,z,100,z > 0,mode='reference')[:,3] for z in start-loss]
        return tuple(on-off)
    return curve


def format_intervals(intervals):
    return ','.join(f'{a}:{b}' for a,b in intervals)


def evaluate(curve):
    cells = {}
    for row in (HERE/'position.txt').read_text().splitlines():
        if not row.startswith('case '):
            continue
        _,e,x,mode,size,*tail = row.split()
        e,x = Q(e),int(x)
        key = e,x,mode
        assert key not in cells
        endpoints = sorted(map(Q,tail[4:6]))
        observation = tuple(map(Q,tail[6:]))
        intervals = compatible(reports(x,e,mode)[1], observation)
        assert [intervals[0][0],intervals[-1][1]] == endpoints
        assert endpoints[1]-endpoints[0] == Q(size)
        r,p,c,t,u = solve(intervals,curve)
        assert all(isfinite(q) for q in (r,p,c))
        assert any(a <= u <= b for a,b in intervals)
        assert 0 <= r <= p+TOL and p <= c+TOL
        assert p <= 1.2*r+TOL and c <= 2*r+TOL
        if len(intervals) == 1:
            assert abs(p-c) <= TOL
        if not Q(size):
            assert r == p == c == 0
        if len(intervals) == 2 and all(l==h for l,h in intervals):
            assert abs(c-2*r) <= TOL
        cells[key] = intervals,r,p,c,t,u
    assert len(cells) == 260
    return cells


def run():
    cells = evaluate(renderer())
    for e in (Q(1),Q(0),Q(1,4),Q(4)):
        for mode in ('levels','final','change','moved','located'):
            for x in CENTRES:
                intervals,r,p,c,t,u = cells[e,x,mode]
                print('case',e,x,mode,format_intervals(intervals),
                      *(f'{v:.12e}' for v in (r,p,c,float(t),float(u))))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
