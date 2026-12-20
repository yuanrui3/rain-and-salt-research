"""Optional source replay with the two documented empty entries only."""
from io import BytesIO
import sys
from zipfile import ZipFile

from directory import BASE, LIMIT
from empty import EMPTY, sizes
from profiles import PARTIAL, cells, join, parse, score


def read_profiles(read):
    groups = {}
    for j in range(1, 30):
        if j == 26:
            continue
        lines = []
        for phase in ('Initial', 'Final'):
            for line in (1, 2, 3):
                name = f'T{j:02}_{phase}_{line}.txt'
                raw = read(name)
                if name in EMPTY:
                    if raw != b'':
                        raise ValueError(f'{name}: expected zero bytes')
                    lines.append(None)
                else:
                    try:
                        lines.append(parse(raw))
                    except ValueError as error:
                        raise ValueError(f'{name}: {error}') from error
        groups[j] = lines
    return groups


def load(stream):
    package = stream.read(LIMIT+1)
    sizes(package)  # Verify digest, exact inventory and sizes before reading.
    with ZipFile(BytesIO(package)) as source:
        return read_profiles(lambda name: source.read(BASE+name))


def report(groups):
    output = ['count test coverage original retained',
              'score test bins supported positive max_relative first_bin lines above_005 above_01 above_02']
    for j in range(1, 30):
        test = f'T{j:02}'
        if j == 26:
            output.append('count T26 missing')
            continue
        rows = groups[j]
        if j == 5:
            assert [i for i, row in enumerate(rows) if row is None] == [2, 5]
            counts = join(len(row) if row is not None else 0 for row in rows)
            output.append(f'count T05 missing_line3 {counts} unavailable')
            continue
        label = 'partial' if j in PARTIAL else 'unflagged'
        _, _, kept, _ = cells(rows, 64)
        counts = join(kept) if kept else 'no_interval'
        output.append(f'count {test} {label} {join(map(len, rows))} {counts}')
        for n in (64, 32, 128):
            output.append(f'score {test} {n} '+score(rows, n))
    return '\n'.join(output)


if __name__ == '__main__':
    if not __debug__ or sys.argv[1:] != ['--source']:
        raise SystemExit('Enable assertions and supply --source with the pinned package on stdin.')
    print(report(load(sys.stdin.buffer)))
