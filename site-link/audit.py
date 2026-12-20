"""Recompute record multiplicities by successive state transitions."""
from collections import Counter
from itertools import product
from pathlib import Path


def histories():
    visits = {((3, 2, 1),)}
    for _ in range(4):
        new = set()
        for path in visits:
            # Clipping at zero may lead to duplicates. Count states just once.
            for step in product((0, 1), repeat=3):
                row = tuple(max(0, x-y) for x, y in zip(path[-1], step))
                new.add(path+(row,))
        visits = new
    return visits


def encode(path, mode):
    key = []
    for t, row in enumerate(path[1:], 1):
        if mode == 'labelled':
            key.extend(row)
        elif mode == 'sum':
            key.append(sum(row))
        elif mode != 'sparse' or t % 2 == 0:
            key.extend(sorted(row))
            if mode == 'anchor2' and t == 2:
                key.append(row[0])
    return tuple(key)


def audit(text):
    paths = histories()
    rows = text.splitlines()
    assert rows[0].split() == ('mode records multi_code_records multi_code_histories '
                               'status3_histories max_codes').split()
    assert rows[6] == f'histories {len(paths)}'
    ambiguous = {}
    for row, mode in zip(rows[1:6], ('labelled','sorted','anchor2','sum','sparse'), strict=True):
        buckets = {}
        for path in paths:
            key = encode(path, mode)
            code = next((t for t in range(1, 5) if path[t][0] < 2), 5)
            buckets.setdefault(key, Counter())[code] += 1
        uncertain = {k: v for k, v in buckets.items() if len(v) > 1}
        if mode == 'sorted':
            ambiguous = uncertain
        missing = sum(sum(v.values()) for v in uncertain.values())
        status = sum(sum(v.values()) for v in buckets.values() if len({x < 4 for x in v}) > 1)
        expected = [len(buckets), len(uncertain), missing, status, max(map(len, buckets.values()))]
        assert row.split() == [mode]+list(map(str, expected))
    if not ambiguous:
        assert len(rows) == 7
        return
    key = min(ambiguous)
    codes = ambiguous[key]
    for row, code in zip(rows[7:], (min(codes), max(codes)), strict=True):
        name, label, *visits = row.split()
        assert name == 'witness' and label == ('censored' if code == 5 else str(code))
        path = tuple(tuple(map(int, v)) for v in visits)
        assert path in paths and encode(path, 'sorted') == key
        assert all((r[0] >= 2) == (t < code) for t, r in enumerate(path))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    audit(Path(__file__).with_name('results.txt').read_text(encoding='ascii'))
    print('PASS complete state enumeration, record counts, status and witnesses')
