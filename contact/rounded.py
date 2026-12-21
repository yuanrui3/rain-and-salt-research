"""Replay the one predeclared contact fixture. Run test_resolution.py first."""
from resolution import observe, effect, interval, possible, enumerate_levels
from witness import assess
from test_witness import packet

STEPS = (1, 2, 4, 8, 16)


def series(end):
    records = packet('ordinary')
    for branch in records:
        branch['rows'] = branch['rows'][:end+1]
    status = assess(records)
    assert status['end'] == end and status['release'] == (3, 4)
    assert status['storage'] == ('observed' if end >= 6 else 'incomplete')
    levels = {b['command']:[r['level'] for r in b['rows']] for b in records if b['policy'] == 'ample'}
    history = tuple(zip(levels['hit'], levels['miss'], strict=True))
    assert effect(history) == status['effect']
    return history


def label(result):
    return '/'.join(map(str, result))


def row(history):
    return ' '.join(f'{x},{y}' for x, y in history)


def run():
    full = series(12)
    print('raw', row(full))
    for q in STEPS:
        rounded = observe(full, q)
        print('readings', q, row(rounded))
        for end in range(4, 13):
            history = series(end)
            assert history == full[:end+1]
            data = rounded[:end+1]
            for original, record in zip(history, data, strict=True):
                for x, y in zip(original, record, strict=True):
                    a, b = interval(y, q)
                    assert a <= x <= b
            witnesses = possible(data, q)
            assert set(witnesses) == enumerate_levels(data, q)
            exact, direct = effect(history), effect(data)
            assert exact in witnesses and direct in witnesses
            print('case', q, end, label(exact), label(direct), *(label(k) for k in witnesses))
            if len(witnesses) > 1:
                for key, example in witnesses.items():
                    assert observe(example, q) == data and effect(example) == key
                    print('witness', q, end, label(key), row(example))
            if (q, end) == (4, 12):
                primary = (len(witnesses) == 1)
    print('primary_unique', primary)


if __name__ == '__main__':
    run()
