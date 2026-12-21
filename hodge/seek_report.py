"""Summaries for independent nonzero records and full grouped sequences."""
from fractions import Fraction
from pathlib import Path
from seek import WIDTH
from seek_source import sequences
from seek_verify import verify


def comparisons(entries, verified, family):
    for change in ('nonzero', 'zero'):
        pairs = []
        for key, visits in entries.items():
            if key[0] != family:
                continue
            _, read = verified[key, 1]
            for (_, row), payload in zip(visits, read):
                if row['change'] == change:
                    pairs.append((int(row['indexed']), payload+4))
        a = sum(x for x, _ in pairs)
        b = sum(y for _, y in pairs)
        yield (family, change, len(pairs), a, b, a-b,
               sum(x < y for x, y in pairs), sum(x == y for x, y in pairs),
               sum(x > y for x, y in pairs))


def traffic(entries, verified, family):
    keys = [key for key in entries if key[0] == family]
    n = len(keys)*9
    yield family, 'Fixed', n*WIDTH, Fraction(WIDTH), WIDTH
    sizes = [int(row['bytes']) for key in keys for _, row in entries[key]]
    yield family, 'Four', sum(sizes)+4*n, Fraction(sum(sizes), n), max(sizes)
    for visits in (1, 3, 9):
        total = sum(verified[key, visits][0] for key in keys)
        reads = [x for key in keys for x in verified[key, visits][1]]
        assert len(reads) == n
        assert sum(reads) == visits*(total-4*(n//visits))
        yield family, f'D{visits}', total, Fraction(sum(reads), n), max(reads)


def results():
    entries = sequences()
    archive = Path(__file__).with_name('seek_streams.txt').read_text().splitlines()
    verified, differences = verify(entries, archive)
    if differences:
        import sys
        print(f'{differences} regenerated streams differ. Reporting archived sizes.',
              file=sys.stderr)
    primary, grouped = [], []
    for family in ('Direct', 'Cosine', 'Split'):
        primary.extend(comparisons(entries, verified, family))
        grouped.extend(traffic(entries, verified, family))
    assert primary[0][2:4] == (36, 3566)
    return primary, grouped


if __name__ == '__main__':
    primary, grouped = results()
    print('family change n four deflate four_minus_deflate wins ties losses')
    for row in primary:
        print(*row)
    print('family format stored mean_read max_read')
    for row in grouped:
        print(*row)
