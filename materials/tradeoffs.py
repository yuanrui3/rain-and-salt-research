"""Retrospective sign audit using the published seven-decimal errors."""
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def compare():
    rows = {}
    for line in (ROOT / 'results.txt').read_text().splitlines():
        fields = line.split()
        if len(fields) != 5 or fields[0] not in ('100', '101', '102', '103'):
            continue
        key = (int(fields[0]), fields[1])
        if key in rows:
            raise ValueError(key)
        rows[key] = tuple(map(Decimal, fields[2:]))
    sites = range(100, 104)
    for a, b in [('frozen', 'procedural'), ('procedural', 'linear'),
                 ('neural', 'procedural')]:
        cells = []
        for j in range(3):
            diff = [rows[i,a][j] - rows[i,b][j] for i in sites]
            if min(map(abs, diff)) <= Decimal('0.0000001'):
                raise ValueError('Unresolved at report precision')
            cells.append(f'{min(diff):+.7f} to {max(diff):+.7f}')
            if a == 'procedural' and j == 2:
                assert [i for i, d in zip(sites, diff) if d > 0] == [101]
        yield '| ' + ' | '.join(cells) + ' |'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    lines = (ROOT / 'README.md').read_text().splitlines()
    ranges = list(compare())
    assert len(ranges) == 3
    for label, row in zip(('Fixed frost − quadratic', 'Quadratic − linear',
                           'Network − quadratic'), ranges):
        assert lines.count('| ' + label + ' ' + row) == 1
