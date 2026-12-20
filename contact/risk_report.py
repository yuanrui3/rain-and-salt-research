"""Apply the registered roughness ordering rule to all recorded probe designs."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

from position import ERRORS, CENTRES, MODES, PAIRS, reports
from position_risk import width, order

OUTCOMES = ('smaller', 'equal', 'larger', 'unresolved')


def run():
    data = {}
    for line in Path(__file__).with_name('position.txt').read_text().splitlines():
        if not line.startswith('case '):
            continue
        _, e, x, mode, d, *_ = line.split()
        key = Q(e), int(x), mode
        assert key not in data
        data[key] = Q(d)
    assert set(data) == set(product(ERRORS, CENTRES, MODES))
    widths = {}
    for (e, x, mode), d in data.items():
        _, rows = reports(x, e, mode)
        w = width(rows)
        assert 0 <= w <= d <= 1
        widths[e, x, mode] = w
        print('support', e, x, mode, d, w)
    for e in (Q(1), Q(0), Q(1,4), Q(4)):
        for a,b in PAIRS:
            counts = Counter()
            unknown = []
            for x in CENTRES:
                i, j = (e,x,a), (e,x,b)
                decision = order(data[i], widths[i], data[j], widths[j])
                counts[decision] += 1
                if decision == 'unresolved':
                    unknown.append(str(x))
                print('comparison', e, x, a, b, decision)
            print('summary', e, a, b, *(counts[r] for r in OUTCOMES), ','.join(unknown) or '-')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
