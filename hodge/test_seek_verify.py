"""Mutation checks for archived candidate streams, using invented data."""
from seek_candidates import archive
from seek_verify import verify
from seek_report import comparisons, traffic
from fractions import Fraction


def artificial_costs():
    key = ('toy', 'material', 'out')
    rows = [(b'', {'bytes': str(n), 'indexed': str(n+4),
                   'change': 'zero' if i >= 6 else 'nonzero'})
            for i, n in enumerate([2, 3, 4]*3)]
    population = {key: rows}
    sizes = {(key, 1): (63, (3,)*9), (key, 3): (32, (3,)*3+(7,)*3+(10,)*3),
             (key, 9): (21, (17,)*9)}
    assert list(comparisons(population, sizes, 'toy')) == [
        ('toy', 'nonzero', 6, 42, 42, 0, 2, 2, 2),
        ('toy', 'zero', 3, 21, 21, 0, 1, 1, 1)]
    assert list(traffic(population, sizes, 'toy')) == [
        ('toy', 'Fixed', 1926, 214, 214), ('toy', 'Four', 63, 3, 4),
        ('toy', 'D1', 63, 3, 3), ('toy', 'D3', 32, Fraction(20, 3), 10),
        ('toy', 'D9', 21, 17, 17)]
    rows[0][1].update({'bytes': '1', 'indexed': '5'})
    assert next(comparisons(population, sizes, 'toy'))[5] == -1


def main():
    artificial_costs()
    key = ('fake', 'material', 'in')
    series = {key: [(bytes([i])*214, None) for i in range(9)]}
    lines = list(archive(series))
    result, n = verify(series, lines)
    assert len(result) == 3 and n == 0 and len(lines) == 14
    swapped = lines.copy()
    swapped[1], swapped[2] = swapped[2], swapped[1]
    for bad in (lines+['junk'], lines[:1]+lines[2:], lines[:-1],
                lines[:-1]+[lines[-1]+'00'], swapped):
        try:
            verify(series, bad)
        except (ValueError, AssertionError, StopIteration):
            continue
        raise AssertionError('accepted corrupt archive')
    print('PASS synthetic replay and five corrupt archives')


if __name__ == '__main__':
    main()
