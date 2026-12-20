"""Independent event-based coefficients, elimination and witness checks."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

from check_position import snapshots, specification
from cover_eliminate import contains, eliminate, is_covered_by, lines
from cover_report import coefficients
from endpoint_cover import projection, segments

HERE = Path(__file__).resolve().parent


def verify(report):
    targets = set()
    for r in (HERE/'slope.txt').read_text().splitlines():
        row = r.split()
        if row[0] == 'case' and row[-1] == 'open':
            assert row[1] == '0' and row[3] == 'moved'
            targets.add((int(row[2]), row[4]))
    previous = [r.split() for r in (HERE/'risk.txt').read_text().splitlines()]
    sizes = {(int(r[2]), r[3]): Q(r[4]) for r in previous if r[:2] == ['support','0']}
    table = snapshots()
    seen = set()
    for r in report:
        tag, x, other, size, n, m, forward, back, decision, *extra = r.split()
        x = int(x)
        assert tag == 'case' and (x,other) in targets and (x,other) not in seen
        seen.add((x,other))
        models = []
        parts = []
        for mode, count in [('moved',n),(other,m)]:
            raw = specification(table,x,Q(0),mode)
            functions = [values[0][:2] for values in raw.values()]
            assert all(len(v) == 1 and v[0][2] == 0 for v in raw.values())
            assert all(slope for _,slope in functions)
            assert sorted(functions) == sorted(coefficients(x,mode))
            pieces = lines(functions)
            assert len(pieces) == int(count)
            assert pieces == segments(functions)
            assert max(b-a for piece in pieces for a,b in piece) == Q(size) == sizes[x,mode]
            models.append(functions)
            parts.append(pieces)

        for a,b in product(*parts):
            assert projection(a,b) == eliminate(a,b)
            assert projection(b,a) == eliminate(b,a)
        moved, fixed = parts
        assert forward == 'yes' and is_covered_by(fixed,moved)
        if is_covered_by(moved,fixed):
            assert back == 'yes' and decision == 'tie' and not extra
        else:
            assert back == 'no' and decision == 'open'
            a,b = map(Q,extra)
            assert 0 <= a < b <= 1
            assert any(u+v*a == w+z*b for (u,v),(w,z) in product(models[0], repeat=2))
            assert not any(contains(piece,(a,b)) for piece in fixed)
            assert (x,other) == (2,'final')
            assert fixed == [((0,0),(1,1)), ((0,Q(1,6)),(Q(25,81),1))]
            assert (a,b) == (Q(45,1258),Q(218,629))
            assert Q(1,6)+Q(27,10)*a < b
    assert seen == targets and len(seen) == 9
    print('PASS nine cases, all segment projections, both directions and any open witnesses')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    verify((HERE/'cover.txt').read_text().splitlines())
