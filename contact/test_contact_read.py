"""Verify archive labels, integer overlap and all minimum schedules."""
from itertools import combinations
from pathlib import Path
from contact_read import records, separate

HERE = Path(__file__).resolve().parent


def original(name, t):
    if name == 'none':
        return 0
    if name == 'threshold':
        return {2: 11, 3: -11, 4: 10, 5: -10}.get(t, 0)
    if name in ('return', 'late-return'):
        return 80*int(2 <= t <= 4 or t == (9 if name == 'return' else 11))
    return 80*int(2 <= t <= 8)


def rebuild():
    inputs = records()
    effects = {}
    changes = {}
    for line in (HERE/'witness.txt').read_text().splitlines():
        row = line.split()
        if row[0] == 'case' and row[2] == '12':
            effects[row[1]] = row[4]
            assert row[3] == 'observed'
        if row[0] == 'sample' and row[2] != 'time':
            changes[row[1], int(row[2])] = tuple(map(int, row[3:5]))
    assert set(inputs) == set(effects)
    labels, data = {}, {}
    for name in sorted(effects):
        tags, obs = inputs[name]
        assert effects[name] == '/'.join(map(str, tags['loss']))
        shift = False
        levels = []
        for t in range(13):
            x, y = changes[name, t] if t >= 6 else (0, 0)
            shift |= abs(x) > 10 or abs(y) > 10
            h = 1000+original(name, t)
            levels.append((h, 1000, h+x, 1000+y))
        assert obs['levels'] == levels
        assert obs['metadata'] == inputs['ordinary'][1]['metadata']
        assert tags['shift'] == shift
        data[name] = levels
        labels[name] = dict(case=name, loss=effects[name], shift=shift)
    return labels, data


def intervals(row, view, e):
    if view == 'metadata':
        return [(0, 0)]
    box = [(v-e, v+e) for v in row]
    if view == 'levels':
        return box
    return [(box[j][0]-box[j+1][1], box[j][1]-box[j+1][0]) for j in (0, 2)]


def oracle(labels, data, task, view, error, start):
    clock = range(start, 13)
    windows = {}
    for a, b in combinations(data, 2):
        if labels[a][task] == labels[b][task]:
            continue
        times = set()
        for t in clock:
            x, y = [intervals(data[key][t], view, error) for key in (a, b)]
            if any(max(l, u) > min(r, v) for (l, r), (u, v) in zip(x, y, strict=True)):
                times.add(t)
        windows[a+'/'+b] = times
    missed = [pair for pair, options in windows.items() if not options]
    if missed:
        return len(windows), len(missed), '-', 0, '-', missed[0]
    for n in range(1, len(clock)+1):
        matches = [s for s in combinations(clock, n) if all(not h.isdisjoint(s) for h in windows.values())]
        if matches:
            return len(windows), 0, n, len(matches), ','.join(map(str, matches[0])), '-'
    raise AssertionError('full schedule should work')


def test():
    labels, data = rebuild()
    rows = (HERE/'contact-read.txt').read_text().splitlines()[1:]
    remaining = {(a, b, c, d) for a in ('case', 'loss', 'shift') for b in ('metadata', 'signed', 'levels')
                 for c in (0, 2, 3, 5, 10) for d in (0, 6)}
    for line in rows:
        a, b, c, d, *result = line.split()
        key = a, b, int(c), int(d)
        remaining.remove(key)
        assert list(map(str, oracle(labels, data, *key))) == result
    assert not remaining
    text = (HERE/'ContactRead.md').read_text()
    table = {tuple(r[:4]): r[4:] for r in map(str.split, rows)}
    for task, title in [('case', 'Exact history'), ('loss', 'Ample-branch loss'), ('shift', 'Capacity shift')]:
        pairs, _, _, count, reads, _ = table[task, 'levels', '0', '0']
        signed = table[task, 'signed', '0', '0'][4]
        answer = 'Impossible' if signed == '-' else signed.replace(',', ', ')
        assert f"| {title} | {pairs} | {reads.replace(',', ', ')} | {count} | {answer} |" in text
        assert table[task, 'metadata', '0', '0'][1] == pairs
    assert table['loss', 'signed', '3', '0'][-1] == 'none/threshold'
    assert table['case', 'levels', '5', '0'][-1] == 'delta-limit/ordinary'
    assert table['shift', 'levels', '10', '6'][4] == '6,9'
    assert table['loss', 'levels', '10', '0'][-1] == 'none/threshold'
    for view, limit in [('levels', 10), ('signed', 20)]:
        assert not separate((0,), (limit,), view, 5)
        assert separate((0,), (limit+1,), view, 5)


if __name__ == '__main__':
    test()
