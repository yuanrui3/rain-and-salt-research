"""Exact discrimination within the complete synthetic contact dictionary."""
from itertools import combinations
from test_witness import CASES, packet, assess


def records():
    entries = {}
    for name in sorted(CASES):
        if CASES[name] != 12:
            continue
        branches = packet(name)
        result = assess(branches)
        traces = {(r['command'], r['policy']): r['rows'] for r in branches}
        labels = dict(case=name, loss=result['effect'],
                      shift=any(max(abs(row[1]), abs(row[2])) > 10 for row in result['errors']))
        views = dict(metadata=[], signed=[], levels=[])
        for t in range(13):
            sample = [traces[c, p][t] for p in ('ample', 'limited') for c in ('hit', 'miss')]
            levels = tuple(x['level'] for x in sample)
            views['metadata'].append(tuple(tuple(row[k] for k in sorted(row) if k != 'level')
                                           for row in sample))
            views['signed'].append((levels[0]-levels[1], levels[2]-levels[3]))
            views['levels'].append(levels)
        entries[name] = labels, views
    assert len(entries) == 11
    return entries


def separate(a, b, view, error):
    if view == 'metadata':
        return a != b
    radius = error*(2 if view == 'signed' else 1)
    return any(abs(x-y) > 2*radius for x, y in zip(a, b, strict=True))


def solve(entries, task, view, error, start):
    times = range(start, 13)
    masks = [0]*13
    pairs = []
    for a, b in combinations(entries, 2):
        la, va = entries[a]
        lb, vb = entries[b]
        if la[task] == lb[task]:
            continue
        bit = 1 << len(pairs)
        pairs.append((a, b))
        for t in times:
            if separate(va[view][t], vb[view][t], view, error):
                masks[t] |= bit
    full = (1 << len(pairs))-1
    # Retain shortest subsets for each set of separated pairs.
    best = {0: ((), 1)}
    for t in times:
        for old, (path, count) in list(best.items()):
            new = old | masks[t]
            candidate = path+(t,)
            if new not in best or len(best[new][0]) > len(candidate):
                best[new] = candidate, count
            elif len(best[new][0]) == len(candidate):
                other, n = best[new]
                best[new] = min(candidate, other), n+count
    if full in best:
        path, n = best[full]
        return len(pairs), 0, len(path), n, ','.join(map(str, path)), '-'
    missed = [p for j, p in enumerate(pairs) if not any(m & (1 << j) for m in masks)]
    return len(pairs), len(missed), '-', 0, '-', '/'.join(missed[0])


if __name__ == '__main__':
    data = records()
    print('task view error start pairs unresolved minimum count earliest witness')
    for task in ('case', 'loss', 'shift'):
        for view in ('metadata', 'signed', 'levels'):
            for error in (0, 2, 3, 5, 10):
                for start in (0, 6):
                    print(task, view, error, start, *solve(data, task, view, error, start))
