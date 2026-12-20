"""Optional v1 source replay. Read only named processed profiles, never write members."""
from fractions import Fraction as F
from io import BytesIO
import re
import sys
from zipfile import ZipFile

from check_strip import verify
from directory import BASE, LIMIT, directory, survey
from strip import cells

PARTIAL = {14, 16, 19, 21, 22, 24}
DECIMAL = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?')
LEVELS = (F(1, 200), F(1, 100), F(1, 50))


def parse(raw):
    points = []
    for number, line in enumerate(raw.decode('ascii').splitlines(), 1):
        columns = line.split()
        if not columns:
            continue
        if len(columns) != 2 or not all(DECIMAL.fullmatch(t) for t in columns):
            raise ValueError(f'unexpected columns at row {number}')
        x, y = map(F, columns)
        points.append((x, y))
    if not points:
        raise ValueError('empty profile')
    return points


def load(stream):
    package = stream.read(LIMIT+1)
    names = directory(BytesIO(package))
    missing, repeats, other = survey(names)
    assert missing == [('26', phase, i) for phase in ('Initial','Final') for i in '123']
    assert not repeats and not other
    groups = {}
    with ZipFile(BytesIO(package)) as source:
        for j in range(1, 30):
            if j == 26:
                continue
            lines = []
            for phase in ('Initial', 'Final'):
                for line in (1, 2, 3):
                    path = f'{BASE}T{j:02}_{phase}_{line}.txt'
                    if source.getinfo(path).file_size > 2_000_000:
                        raise ValueError('oversize profile')
                    try:
                        lines.append(parse(source.read(path)))
                    except ValueError as error:
                        raise ValueError(f'{path}: {error}') from error
            groups[j] = lines
    assert len(groups) == 28
    return groups


def join(items):
    return ','.join(map(str, items))


def score(lines, n):
    got = cells(lines, n)
    verify(lines, n, got)
    (a,b), r, count, values = got
    if b <= a:
        return 'no_interval'
    if r is None:
        return 'no_initial'
    if not r:
        return 'no_relief'
    selected = [(j, item) for j, item in enumerate(values) if item is not None]
    if not selected:
        return 'no_bin'
    # The first maximum is retained. Report bin numbers starting from zero.
    j, (error, ids) = max(selected, key=lambda pair:pair[1][0])
    return ' '.join(map(str, (len(selected), sum(z[0]>0 for _, z in selected),
                              error, j, join(ids) if ids else 'none',
                              *(int(error > t) for t in LEVELS))))


def report(groups):
    output = ['count test coverage original retained',
              'score test bins supported positive max_relative first_bin lines above_005 above_01 above_02']
    for j in range(1, 30):
        test = f'T{j:02}'
        if j == 26:
            output.append('count T26 missing')
            continue
        rows = groups[j]
        label = 'partial' if j in PARTIAL else 'unflagged'
        _, _, kept, _ = cells(rows, 64)
        counts = join(kept) if kept else 'no_interval'
        output.append(f'count {test} {label} {join(map(len, rows))} {counts}')
        for n in (64, 32, 128):
            output.append(f'score {test} {n} '+score(rows, n))
    return '\n'.join(output)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    if sys.argv[1:] != ['--source']:
        raise SystemExit('Supply --source and the pinned package on standard input.')
    print(report(load(sys.stdin.buffer)))
