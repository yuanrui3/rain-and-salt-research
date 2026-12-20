"""Recompute widths by projection and audit roughness decisions without the classifier."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

from check_position import audit, snapshots, specification
from position_elimination import project, width as max_separation

HERE = Path(__file__).resolve().parent
CENTRES = range(-6, 7)
ERRORS = (Q(0), Q(1,4), Q(1), Q(4))
MODES = ('final', 'located', 'levels', 'moved', 'change')
PAIRS = (('located','final'), ('levels','final'), ('levels','change'),
         ('change','final'), ('moved','final'), ('moved','change'))


def independent_decision(first, second):
    d, w = first
    e, v = second
    # Equal accessible endpoint distances follow either from full endpoints
    # on both sides or from two complete strips of identical width.
    if d == e:
        if d == 1 or min(w, v) == d:
            return 'equal'
        return 'unresolved'
    short, longer, label = ((d, second, 'smaller') if d < e
                             else (e, first, 'larger'))
    extent = 1 if longer[0] == 1 else longer[1]
    return label if extent > short else 'unresolved'


def verify(lines):
    table = snapshots()
    supports, decisions, totals = {}, {}, {}
    for line in lines:
        tag, error, *parts = line.split()
        e = Q(error)
        if tag == 'support':
            c, mode, d, w = parts
            key = e, int(c), mode
            assert key not in supports
            models = list(specification(table, int(c), e, mode).values())
            # Same-shift explanations can be translated along the path.
            intervals = [project(row, row) for row in models]
            assert all(lo == -hi for lo,hi in intervals)
            width = max(hi for _,hi in intervals)
            distance = max_separation(models)
            assert (Q(d), Q(w)) == (distance, width)
            assert 0 <= width <= distance <= 1
            supports[key] = distance, width
        elif tag == 'comparison':
            c, a, b, outcome = parts
            key = e, int(c), a, b
            assert key not in decisions
            decisions[key] = outcome
        else:
            assert tag == 'summary'
            a,b,*values = parts
            assert (e,a,b) not in totals
            totals[e,a,b] = values

    assert set(supports) == set(product(ERRORS,CENTRES,MODES))
    assert set(decisions) == {(e,x,a,b) for e,x in product(ERRORS,CENTRES) for a,b in PAIRS}
    assert set(totals) == {(e,a,b) for e in ERRORS for a,b in PAIRS}
    for (e,a,b), values in totals.items():
        ordered = []
        for x in CENTRES:
            result = independent_decision(supports[e,x,a], supports[e,x,b])
            assert decisions[e,x,a,b] == result
            ordered.append(result)
        labels = ('smaller','equal','larger','unresolved')
        assert list(map(int,values[:4])) == [ordered.count(r) for r in labels]
        missed = [str(x) for x in CENTRES if decisions[e,x,a,b] == 'unresolved']
        assert values[4:] == [','.join(missed) or '-']
    print('PASS all 260 supports, 312 decisions and 24 summaries including unresolved locations')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    audit(HERE/'position.txt')
    verify((HERE/'risk.txt').read_text().splitlines())
