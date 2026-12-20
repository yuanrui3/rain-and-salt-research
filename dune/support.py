"""How many observed records must disappear to hide all conflicts on a fixed grid?"""
from bisect import bisect_right
from fractions import Fraction as F
from pathlib import Path
import sys

import amended
from check_strip import verify
from profiles import LEVELS, PARTIAL
from strip import cells


def certificate(lines, grid, limit):
    """Return supported bins, conflicting bins and one least-size set of record IDs."""
    (a, b), relief, _, scores = grid
    if not relief or scores is None or all(v is None for v in scores) or limit < 0:
        raise ValueError('expected a scored grid and nonnegative threshold')
    n = len(scores)
    supported = {j for j, value in enumerate(scores) if value is not None}
    conflicts = {j for j in supported if scores[j][0] > limit}
    groups = {j: [[] for _ in lines] for j in conflicts}
    for k, row in enumerate(lines):
        for i, (x, _) in enumerate(row):
            if a <= x <= b:
                j = min(n-1, n*(x-a)//(b-a))
                if j in groups:
                    groups[j][k].append((k, i))
    removed = set()
    for group in groups.values():
        assert all(group)
        removed.update(min(group, key=len))  # Stable first minimum, including ties.
    return supported, conflicts, removed


def audit(lines, grid, limit, answer):
    """Use explicit internal edges and rebuild all surviving ranges after deletion."""
    (a, b), relief, _, scores = grid
    n = len(scores)
    supported, conflicts, removed = answer
    edges = [F(a) + F(j, n)*(b-a) for j in range(1, n)]
    columns = [[{} for _ in lines] for _ in range(n)]
    for k, row in enumerate(lines):
        for i, (x, y) in enumerate(row):
            if a <= x <= b:
                columns[bisect_right(edges, x)][k][k, i] = y
    assert {j for j, col in enumerate(columns) if all(col)} == supported
    assert conflicts <= supported
    expected = set()
    surviving = set()
    for j, col in enumerate(columns):
        if j in conflicts:
            k = min(range(6), key=lambda i: (len(col[i]), i))
            expected.update(col[k])
        after = [[y for key, y in row.items() if key not in removed] for row in col]
        if not all(after):
            continue
        surviving.add(j)
        # Verify intersection of allowable common changes directly.
        tolerance = 2*limit*relief
        low = max(min(f)-max(i)-tolerance for i, f in zip(after[:3], after[3:], strict=True))
        high = min(max(f)-min(i)+tolerance for i, f in zip(after[:3], after[3:], strict=True))
        assert low <= high
    assert expected == removed
    assert surviving == supported-conflicts
    assert conflicts == {j for j in supported if scores[j][0] > limit}


def report(groups, baseline):
    if amended.report(groups)+'\n' != baseline:
        raise ValueError('original comparison mismatch')
    rows = ['test coverage bins cutoff supported conflicts minimum_deletions surviving status']
    for j in range(1, 30):
        name = f'T{j:02}'
        if j in (5, 26):
            rows.append(name + (' missing_line3' if j == 5 else ' missing'))
            continue
        label = 'partial' if j in PARTIAL else 'unflagged'
        lines = groups[j]
        for n in (64, 32, 128):
            grid = cells(lines, n)
            verify(lines, n, grid)
            for limit in LEVELS:
                answer = certificate(lines, grid, limit)
                audit(lines, grid, limit, answer)
                supported, conflicts, removed = answer
                left = len(supported-conflicts)
                status = 'unavailable' if not left else 'reduced' if conflicts else 'unchanged'
                row = (name, label, n, limit, len(supported), len(conflicts), len(removed), left, status)
                rows.append(' '.join(map(str, row)))
    return '\n'.join(rows)


if __name__ == '__main__':
    if not __debug__ or sys.argv[1:] != ['--source']:
        raise SystemExit('Enable assertions and supply --source with the pinned package on stdin.')
    reference = Path(__file__).with_name('bounds.txt').read_text(encoding='ascii')
    print(report(amended.load(sys.stdin.buffer), reference))
