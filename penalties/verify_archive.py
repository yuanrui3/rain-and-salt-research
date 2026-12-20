"""Verify the RMS assumption against exact stored binary magnitudes."""
from fractions import Fraction as Q
from pathlib import Path

import archive
import tail_report


def check_rms(total, fixed, values):
    squares = [Q(x)**2 for x in values]
    energy = sum(squares)
    n = len(values)

    def check(bounds, numerator, count):
        a, b = bounds
        assert count*a*a <= numerator * archive.UNIT**2 <= count*b*b

    check(total, energy, n)
    for interval, x2 in zip(fixed, squares, strict=True):
        check(interval, energy-x2, n-1)


def verify():
    published = [row.split() for row in Path(__file__).with_name('tail_scores.txt')
                 .read_text().splitlines() if row.startswith('tail ')]
    assert len(published) == archive.N * len(archive.CHANNELS)
    rows = iter(published)
    for (name, arms), (field, high, low) in zip(archive.read(), tail_report.original(), strict=True):
        assert name == field
        check_rms(*arms[0], high)
        check_rms(*arms[1], low)
        difference = Q(0)
        h = sorted(high, reverse=True)
        l = sorted(low, reverse=True)
        for k, (a, b, bounds) in enumerate(zip(h, l, archive.ranges(arms), strict=True), 1):
            difference += Q(a)-Q(b)
            assert bounds[0] <= difference*archive.UNIT <= bounds[1]
            _, column, position, _, sign = next(rows)
            assert (column, int(position)) == (field, k)
            outcome = archive.label(k, bounds)
            assert outcome == 'unresolved' or outcome == sign
    print('PASS exact RMS assumptions, all 820 tail intervals and certified signs')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    verify()
