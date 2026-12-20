"""Recount the released per-run bounds without the external profiles."""
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
CUTS = (F('0.005'), F('0.01'), F('0.02'))
ORDER = (64, 32, 128)
PARTIAL = {'T14', 'T16', 'T19', 'T21', 'T22', 'T24'}


@dataclass(frozen=True)
class Score:
    supported: int
    positive: int
    maximum: F
    first: int
    pair: str


def score(n, cells, retained):
    if len(cells) == 1:
        assert cells[0] in ('no_interval', 'no_initial', 'no_relief', 'no_bin')
        assert (retained is None) == (cells[0] == 'no_interval')
        return None
    width, count, ratio, first, witness, *bits = cells
    m, k, r, j = int(width), int(count), F(ratio), int(first)
    assert 0 <= k <= m <= n and m > 0 and min(retained) >= m
    assert 0 <= j < n and r >= 0 and (k == 0) == (r == 0)
    if not k:
        assert j <= n-m  # All supported bins tie, so this must be the first.
    assert bits == [str(int(r > level)) for level in CUTS]
    if r:
        i, h = map(int, witness.split(','))
        assert 1 <= i <= 3 and 1 <= h <= 3 and i != h
    else:
        assert witness == 'none'
    return Score(m, k, r, j, witness)


def nesting(coarse, fine):
    # Each supported child has a supported parent. A child's three ranges
    # can only shrink, so compatibility in a child implies it in its parent.
    if fine is None:
        return
    assert coarse is not None
    assert fine.supported <= 2*coarse.supported
    assert fine.supported-fine.positive <= 2*(coarse.supported-coarse.positive)
    if fine.supported > 2*(coarse.supported-1):
        # Even the worst supported parent must retain at least one child.
        assert fine.maximum >= coarse.maximum


def parse(text):
    rows = iter(text.splitlines())
    assert next(rows) == 'count test coverage original retained'
    assert next(rows) == ('score test bins supported positive max_relative '
                          'first_bin lines above_005 above_01 above_02')
    groups = {'unflagged': {}, 'partial': {}}
    for i in range(1, 30):
        name = f'T{i:02}'
        row = next(rows).split()
        if i == 26:
            assert row == ['count', name, 'missing']
            continue
        if i == 5:
            assert len(row) == 5 and row[:3] == ['count', name, 'missing_line3']
            assert row[4] == 'unavailable'
            sizes = tuple(map(int, row[3].split(',')))
            assert len(sizes) == 6 and min(sizes) == 0
            assert [k for k, v in enumerate(sizes) if v == 0] == [2, 5]
            continue
        label = 'partial' if name in PARTIAL else 'unflagged'
        assert row[:3] == ['count', name, label] and len(row) == 5
        original = tuple(map(int, row[3].split(',')))
        assert len(original) == 6 and min(original) > 0
        kept = None if row[4] == 'no_interval' else tuple(map(int, row[4].split(',')))
        if kept is not None:
            assert len(kept) == 6
            assert all(0 <= b <= a for a,b in zip(original, kept, strict=True))
        results = {}
        reasons = {}
        for n in ORDER:
            cells = next(rows).split()
            assert cells[:3] == ['score', name, str(n)]
            results[n] = score(n, cells[3:], kept)
            reasons[n] = cells[3] if results[n] is None else None
        # The intersection and relief are independent of the subdivision.
        if any(v in ('no_interval', 'no_initial', 'no_relief') for v in reasons.values()):
            assert len(set(reasons.values())) == 1
        if kept is not None:
            assert (sum(kept[:3]) == 0) == (reasons[64] == 'no_initial')
        nesting(results[32], results[64])
        nesting(results[64], results[128])
        groups[label][name] = (original, kept, results)
    assert next(rows, None) is None
    assert [len(t) for t in groups.values()] == [21,6]
    return groups


def summary(groups):
    yield 'coverage runs original retained no_interval'
    for label, group in groups.items():
        observed = sum(sum(before) for before, _, _ in group.values())
        retained = sum(sum(after or ()) for _, after, _ in group.values())
        absent = sum(after is None for _, after, _ in group.values())
        yield f'{label} {len(group)} {observed} {retained} {absent}'
    yield 'group bins runs scored supported unscored_slots positive above_005 above_01 above_02'
    for label, group in groups.items():
        for n in ORDER:
            active = [s[n] for _, _, s in group.values() if s[n] is not None]
            obs = sum(x.supported for x in active)
            pos = sum(x.positive for x in active)
            decisions = [sum(x.maximum > cut for x in active) for cut in CUTS]
            yield ' '.join(map(str, (label, n, len(group), len(active), obs,
                                     n*len(group)-obs, pos, *decisions)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(*summary(parse((HERE/'bounds.txt').read_text())), sep='\n')
