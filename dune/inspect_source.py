"""Optional schema-only check. Do not score or compare visits in this step."""
from decimal import Decimal
from collections import Counter
from io import BytesIO
from fractions import Fraction
from zipfile import ZipFile
import sys

from directory import LIMIT, BASE
from amended import load


def flags(points):
    # Diagnostics only. A finite round value is not by itself a missing code.
    result = []
    for values in zip(*points, strict=True):
        counts = Counter(values)
        result.extend([counts[0], sum(v for k, v in counts.items()
                                      if abs(k) in (999, 9999, 99999, 32767, 32768, 65535)),
                       max(counts.values())])
    return (*result, max(Counter(points).values()))


def inspect(data):
    groups = load(BytesIO(data))
    pooled = []
    lengths = []
    screens = []
    with ZipFile(BytesIO(data)) as z:
        for j, lines in groups.items():
            for k, line in enumerate(lines):
                phase = ('Initial', 'Final')[k // 3]
                member = f'{BASE}T{j:02}_{phase}_{k%3+1}.txt'
                if line is None:
                    assert j == 5 and k in (2, 5)
                    assert z.getinfo(member).file_size == 0
                    continue
                with z.open(member) as f:
                    independent = []
                    for row in f:
                        if not row.strip():
                            continue
                        x, y = (Decimal(s.decode('ascii')) for s in row.split())
                        assert x.is_finite() and y.is_finite()
                        independent.append((Fraction(x), Fraction(y)))
                assert line == independent
                xs, ys = zip(*line)
                lengths.append(len(line))
                screens.append(flags(line))
                pooled.append((min(xs), max(xs), min(ys), max(ys),
                               max(xs)-min(xs), max(ys)-min(ys)))
    assert len(pooled) == 166
    print('processed files and length range', len(pooled), min(lengths), max(lengths))
    print('Range of file metadata, pooled without labels')
    for target, values in zip(('x minimum','x maximum','y minimum','y maximum',
                               'x span','y span'), zip(*pooled), strict=True):
        print(target, float(min(values)), float(max(values)))
    for label, values in zip(('x zero','x possible code','x multiplicity',
                              'y zero','y possible code','y multiplicity','pair multiplicity'),
                             zip(*screens), strict=True):
        print(label, 'max per profile', max(values), 'files above one', sum(v>1 for v in values))


if __name__ == '__main__':
    if sys.argv[1:] != ['--schema-only'] or not __debug__:
        raise SystemExit('Enable assertions and use --schema-only after publishing the plan.')
    inspect(sys.stdin.buffer.read(LIMIT+1))
