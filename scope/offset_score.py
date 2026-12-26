"""Threshold alignment at fixed starting codes. See OffsetPlan.md."""
from fractions import Fraction as F
from itertools import combinations
from statistics import median
from radius_bound import contrast, shared

PAIRS = tuple(combinations((38,115,179,242),2))


def span(values):
    seq = tuple(values)
    return max(seq)-min(seq)


def score(table,i,j):
    assert len(table) == 256 and 0 < i < j < 255
    simultaneous = [(i+k,j+k) for k in (-1,0,1)]
    left = simultaneous + [(i+k+1,j+k) for k in (-1,0)]
    right = simultaneous + [(i+k,j+k+1) for k in (-1,0)]
    b = sum(span(table[k-1:k+2]) for k in (i,j))
    results = []
    for shift,pairs in zip((0,-1,1),(simultaneous,left,right)):
        anchors = F(i,255), F(4*j+shift,1020)
        args = anchors, F(1,255), (table,table)
        value = shared(*args)
        assert value == span(table[u]-table[v] for u,v in pairs)
        assert b == contrast(*args)
        results.append(value)
    a,l,h = results
    assert 0 <= a <= min(l,h) <= max(l,h) <= b
    return a,(l+h)/2


def stats(rows):
    ratios = [a/m for a,m in rows if m > 0]
    n = len(ratios)
    passed = sum(2*a <= m for a,m in rows if m > 0)
    desc = ' | '.join(f'{float(x):.6f}' for x in (
        min(ratios),median(ratios),max(ratios))) if n else '— | — | —'
    return f'{len(rows)-n} | {n} | {desc} | {passed}', passed, n


def report():
    from material_bound import decode
    print('# Shared input errors at aligned and staggered thresholds\n')
    print('The [protocol](OffsetPlan.md) holds starting codes and reachable codes fixed. '
          'A is the largest absolute contrast at aligned thresholds. M averages the two '
          'staggered maxima. The final column counts eligible cases before rounding.\n')
    print('| Method | Codes | M = 0 | M > 0 | Min A/M | Median | Max | 2A ≤ M |')
    print('|---|---|---:|---:|---:|---:|---:|---:|')
    for mode in ('neural','analytic','base'):
        tables = [tuple(F(float(x)) for x in row) for row in decode(mode)]
        assert len(tables) == 16
        all_rows = []
        for i,j in PAIRS:
            rows = [score(t,i,j) for t in tables]
            all_rows.extend(rows)
            print(f'| {mode} | {i}, {j} | {stats(rows)[0]} |')
        summary,p,n = stats(all_rows)
        print(f'| {mode} | All | {summary} |')
        if mode == 'neural':
            decision = ('The neural criterion is unresolved.' if not n else
                        f'The neural material {"met" if 2*p > n else "missed"} the strict majority criterion ({p} of {n}).')
    print()
    print(decision)
    print()
    print('An ideal affine ramp already gives zero aligned contrast. The shared offsets '
          'and synthetic calibration sites give no estimate of how often this happens '
          'under weather changes or how visible the difference is.')
    print()
    print('Run `python scope/offset_score.py` to reproduce this table.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report()
