"""Verify which storms contributed to four equal counts."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path

CONDITIONS = tuple(product(('neural', 'analytic'), ('reference', 'predicted')))
PATTERNS = tuple(map(''.join, product('01', repeat=4)))


def distribution(groups, keys):
    if tuple(groups) != CONDITIONS or any(tuple(g) != keys for g in groups.values()):
        raise ValueError('Wrong condition or key order')
    payloads = [k[1:] for k in keys]
    if len(set(payloads)) != len(keys) or any(k[0] != i for i, k in enumerate(keys)):
        raise ValueError('Duplicate inputs or incorrect positions')
    result = Counter()
    for k in keys:
        labels = [g[k] for g in groups.values()]
        if any(len(s) != 6 or not set(s) <= set('LTH') for s in labels):
            raise ValueError('Invalid label')
        result[''.join('1' if s == 'LLHHHH' else '0' for s in labels)] += 1
    return tuple(result[p] for p in PATTERNS)


def summary(counts):
    if len(counts) != 16 or any(type(n) is not int or n < 0 for n in counts):
        raise ValueError('Bad histogram')
    def hit(cols):
        return sum(n for p, n in zip(PATTERNS, counts) if all(p[j] == '1' for j in cols))
    return ([hit([j]) for j in range(4)], [hit(pair) for pair in combinations(range(4), 2)],
            sum(counts[1:]), counts[-1])


def replay():
    import accuracy_transfer as previous
    z, w = previous.measure.replay.fixture()
    keys = tuple((i, z[2*i:2*i+2].tobytes(), w[2*i:2*i+2].tobytes()) for i in range(164))
    groups, coverage = previous.replay()
    raw = chr(10).join(previous.report(groups, coverage))+chr(10)
    assert raw == (Path(previous.__file__).parent/'accuracy_transfer.txt').read_text()
    counts = distribution(groups, keys)
    totals, overlaps, union, shared = summary(counts)
    assert totals == [5]*4 and sum(counts) == 164 and union <= 9
    print('patterns in binary order 0000 through 1111')
    print(*counts)
    print('totals', *totals, 'overlaps', *overlaps, 'union', union, 'shared', shared)
    return groups, counts


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    replay()
