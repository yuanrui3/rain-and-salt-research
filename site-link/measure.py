"""Exhaustive labelled paths and checks against matching and state propagation."""
from collections import defaultdict
from itertools import combinations, product
from math import comb

from records import START, MODES, CENSORED, filter_codes, slot_codes, rank_codes


def series(initial):
    # A trajectory is determined by which distinct ticks lose one unit.
    for n in range(initial+1):
        for drops in combinations((1, 2, 3, 4), n):
            yield tuple(initial-sum(d <= t for d in drops) for t in range(5))


def records(path):
    visits = path[1:]
    ranks = tuple(tuple(sorted(row)) for row in visits)
    anchored = list(ranks)
    anchored[1] = ranks[1]+(path[2][0],)
    return dict(labelled=visits, sorted=ranks, anchor2=tuple(anchored),
                sum=tuple(map(sum, visits)), sparse=(None, ranks[1], None, ranks[3]))


def replay(path, start=START, scale=1):
    assert path[0] == tuple(scale*x for x in start)
    assert len(path) == 5 and all(len(r) == 3 for r in path)
    for past, now in zip(path, path[1:]):
        assert all(a-b in (0, scale) and b >= 0 for a, b in zip(past, now))
    # Monotone recovery makes the number of resolved visits the crossing
    # index. Five resolved visits represent censoring, not a visit at tick 5.
    code = sum(row[0] > scale for row in path)
    assert code in (2, 3, 4, CENSORED)
    assert (code > 3) == (path[3][0] > scale)
    return code


def transform(path, swap, factor):
    return tuple((a*factor, b*factor, c*factor)
                 for a, b, c in ((x, z, y) if swap else (x, y, z) for x, y, z in path))


def calculate():
    by_mode = {m: defaultdict(dict) for m in MODES}
    sequence = {}
    invariants = {(swap, scale): {m: {} for m in MODES}
                  for swap, scale in ((True, 1), (False, 7), (True, 7))}
    for columns in product(*(series(v) for v in START)):
        path = tuple(zip(*columns))
        assert path not in sequence
        crossing = replay(path)
        data = sequence[path] = records(path)
        for m, obs in data.items():
            by_mode[m][obs].setdefault(crossing, []).append(path)
        for (swap, scale), maps in invariants.items():
            changed = transform(path, swap, scale)
            start = (3, 1, 2) if swap else START
            assert replay(changed, start, scale) == crossing
            for m, obs in records(changed).items():
                assert maps[m].setdefault(data[m], obs) == obs

    expected = 1
    for v in START:
        expected *= sum(comb(4, i) for i in range(v+1))
    assert len(sequence) == expected
    for maps in invariants.values():
        for m, mapping in maps.items():
            assert len(set(mapping.values())) == len(mapping) == len(by_mode[m])

    results = ['mode records multi_code_records multi_code_histories status3_histories max_codes']
    for m, groups in by_mode.items():
        multi = hits = status = biggest = total = 0
        for rec, buckets in groups.items():
            codes = set(buckets)
            assert codes == filter_codes(m, rec)
            if m in ('sorted', 'anchor2'):
                assert codes == slot_codes(m, rec)
                assert codes == rank_codes(m, rec)
            n = sum(len(paths) for paths in buckets.values())
            total += n
            biggest = max(biggest, len(codes))
            if len(codes) > 1:
                multi += 1
                hits += n
            if min(codes) <= 3 < max(codes):
                status += n
        assert 0 <= status <= hits <= total == expected
        if m == 'labelled':
            assert len(groups) == total and biggest == 1
        results.append(' '.join(map(str, (m, len(groups), multi, hits, status, biggest))))

    for rec in sequence.values():
        full, unlinked, anchor, sums, thin = (set(by_mode[m][rec[m]]) for m in MODES)
        assert full <= anchor <= unlinked <= sums
        assert unlinked <= thin

    groups = by_mode['sorted']
    ambiguous = [rec for rec, buckets in groups.items() if len(buckets) > 1]
    results.append('histories '+str(expected))
    if ambiguous:
        record = min(ambiguous)
        cases = groups[record]
        for code in (min(cases), max(cases)):
            path = min(cases[code])
            assert replay(path) == code and records(path)['sorted'] == record
            tag = 'censored' if code == CENSORED else str(code)
            results.append('witness '+tag+' '+' '.join(''.join(map(str, r)) for r in path))
    return '\n'.join(results)+'\n'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(calculate(), end='')
