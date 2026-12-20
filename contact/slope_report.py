"""Check the additional diameter rule while preserving every original decision."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path

from risk_slope import compare

HERE = Path(__file__).resolve().parent


def decide(lines):
    sizes, decisions = {}, {}
    for line in lines:
        row = line.split()
        if row[0] == 'support':
            _, e, x, mode, d, _ = row
            assert (e,x,mode) not in sizes
            sizes[e,x,mode] = Q(d)
        elif row[0] == 'comparison':
            _, e, x, a, b, old = row
            assert (e,x,a,b) not in decisions
            decisions[e,x,a,b] = old
    assert len(sizes) == 260 and len(decisions) == 312
    assert list(decisions.values()).count('unresolved') == 65
    for (e,x,a,b), old in decisions.items():
        left, right = sizes[e,x,a], sizes[e,x,b]
        additional = compare(left,right)
        if old != 'unresolved':
            if additional != 'unresolved' and additional != old:
                raise ValueError('direction conflicts with the original ordering')
            status = 'agrees' if additional == old else 'original'
        elif additional == 'unresolved':
            status = 'open'
        else:
            status = 'zero' if min(left,right) == 0 else 'positive'
        yield e, x, a, b, old, additional, status


def run():
    rows = list(decide((HERE/'risk.txt').read_text().splitlines()))
    totals = Counter()
    locations = {}
    for e,x,a,b,old,additional,status in rows:
        print('case', e,x,a,b,old,additional,status)
        decision = old if old != 'unresolved' else additional
        totals[status,decision] += 1
        if status == 'open':
            locations.setdefault((e,a,b), []).append(x)
    for (status,label), count in sorted(totals.items()):
        print('count', status, label, count)
    for key, positions in locations.items():
        print('open', *key, ','.join(positions))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
