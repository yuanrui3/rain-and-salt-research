"""Verify the complete score table before counting matched changes."""
from math import isfinite
from pathlib import Path
from statistics import median

from splits import assignments

HERE = Path(__file__).resolve().parent
CHANNELS = ('ice', 'byte_rough', 'byte_normal', 'continuous_rough', 'continuous_normal')


def direction(d):
    if abs(d) <= 1e-9:
        return 'T'
    return 'H' if d > 0 else 'L'


def parse(lines, expected):
    assert lines[0] == 'assignment digest channel main both difference direction'
    data = []
    for row, target in zip(lines[1:], expected, strict=True):
        k, digest, name, main, both, delta, flag = row.split()
        assert (k, digest, name) == target
        a, b, d = map(float, (main, both, delta))
        assert all(map(isfinite, (a, b, d))) and min(a, b) >= 0
        assert b - a == d and flag == direction(d)
        data.append(d)
    assert len(data) == 165
    grouped = [data[i:i+5] for i in range(0, len(data), 5)]
    assert ''.join(map(direction, grouped[0])) == 'LHHHH'
    return grouped[1:]


def describe(rows):
    assert len(rows) == 32
    print('channel lower tied higher minimum median maximum')
    for name, values in zip(CHANNELS, zip(*rows, strict=True), strict=True):
        labels = list(map(direction, values))
        stats = min(values), median(values), max(values)
        print(name, *(labels.count(c) for c in 'LTH'), *(f'{v:.10e}' for v in stats))
    for name, i in (('byte', 1), ('continuous', 3)):
        matched = [k for k, row in enumerate(rows, 1)
                   if [direction(row[j]) for j in (0, i, i+1)] == ['L', 'H', 'H']]
        print('joint', name, len(matched), 'of', len(rows), 'ids', *matched)


def run():
    expected = [(str(k), digest, channel) for k, _, digest in assignments()
                for channel in CHANNELS]
    lines = (HERE/'scores.txt').read_text(encoding='ascii').splitlines()
    rows = parse(lines, expected)
    assert direction(1e-9) == direction(-1e-9) == 'T'
    for fault in ('drop', 'duplicate', 'membership', 'arms', 'flag', 'nonfinite'):
        altered = lines.copy()
        fields = altered[6].split()
        assert fields[3] != fields[4]
        if fault == 'drop':
            altered.pop()
        elif fault == 'duplicate':
            altered[7] = altered[6]
        else:
            if fault == 'membership':
                fields[1] = lines[1].split()[1]
            elif fault == 'arms':
                fields[3], fields[4] = fields[4], fields[3]
            elif fault == 'flag':
                fields[6] = 'H' if fields[6] != 'H' else 'L'
            else:
                fields[4] = 'nan'
            altered[6] = ' '.join(fields)
        try:
            parse(altered, expected)
        except (AssertionError, ValueError):
            continue
        raise AssertionError(fault)
    describe(rows)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
