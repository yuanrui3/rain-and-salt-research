"""Validate table rounding, design coverage and metric reversals."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEYS = list(product(['2', '10'], ['WeatherFlag', 'Combined'], ['table', 'neural']))


def read(raw, squared):
    rows = {}
    lengths = {}
    for line in raw.splitlines()[1:]:
        parts = line.split()
        assert len(parts) == 7+int(squared)
        key = tuple(parts[:3])
        method = parts[-4]
        assert (key, method) not in rows
        rows[key, method] = list(map(D, parts[-3:]))
        if squared:
            length = D(parts[3])
            assert 0 < length <= 1 and lengths.setdefault(key, length) == length
    assert set(rows) == set(product(KEYS, ('mid', 'unit', 'fit')))
    return rows, lengths


def check(text, square, distance):
    rows, lengths = read(square, True)
    other, _ = read(distance, False)
    assert f'length {min(lengths.values()):.6f}' in text
    actual = [s for s in text.splitlines() if s.startswith(('| 2 s', '| 10 s'))]
    expected = []
    tol = D('0.000001')
    for key in KEYS:
        step, arm, fit = key
        e, a, i = rows[key, 'unit']
        assert e > tol and a < -tol and i < -tol
        values = other[key, 'unit']
        assert min(values) > tol
        cells = [step+' s', arm, fit.title()]
        cells.extend(f'{v:+.3f}'.replace('-', '−') for v in [e, a, i, values[2]])
        expected.append('| ' + ' | '.join(cells) + ' |')
    assert actual == expected


if __name__ == '__main__':
    raw = [(HERE/f).read_text() for f in ('Unit.md', 'unit-blend.txt', 'unit-distance.txt')]
    check(*raw)
    for k, token in [(0, '+12.790'), (0, '0.999995'), (1, '-0.762228030'), (2, '9.355335223')]:
        assert raw[k].count(token) == 1
        changed = raw.copy()
        changed[k] = raw[k].replace(token, '0')
        try:
            check(*changed)
        except AssertionError:
            continue
        raise AssertionError('Accepted a corrupted report')
    print('PASS all eight unit blends, both metrics and four mutations')
