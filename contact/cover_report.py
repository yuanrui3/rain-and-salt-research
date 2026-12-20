"""Apply interval coverage to just the remaining zero-error comparisons."""
from fractions import Fraction as Q
from pathlib import Path

from endpoint_cover import segments, uncovered
from position import reports

HERE = Path(__file__).resolve().parent


def cases():
    result = []
    for line in (HERE/'slope.txt').read_text().splitlines():
        row = line.split()
        if row[0] == 'open':
            _, e, a, b, centres = row
            assert e == '0' and a == 'moved' and b in ('change','final')
            result.extend((int(x), b) for x in centres.split(','))
    assert len(set(result)) == len(result) == 9
    return result


def coefficients(centre, mode):
    _, readouts = reports(centre, Q(0), mode)
    assert all(len(row) == 1 and row[0][2] == 0 for row in readouts)
    return [row[0][:2] for row in readouts]


def run():
    sizes = {}
    for line in (HERE/'position.txt').read_text().splitlines():
        row = line.split()
        if row[:2] == ['case','0']:
            sizes[int(row[2]),row[3]] = Q(row[4])
    for x,other in cases():
        moved, fixed = [segments(coefficients(x,k)) for k in ('moved',other)]
        span = sizes[x,other]
        for model,parts in [('moved',moved),(other,fixed)]:
            assert max(b-a for line in parts for a,b in line) == sizes[x,model] == span
        assert uncovered(fixed,moved) is None
        witness = uncovered(moved,fixed)
        print('case',x,other,span,len(moved),len(fixed),'yes',
              'yes' if witness is None else 'no',
              *(['tie'] if witness is None else ['open',*witness]))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
