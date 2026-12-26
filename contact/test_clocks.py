"""Recount the film study by horizontal strips, without either replay engine."""
from fractions import Fraction
from pathlib import Path


def recount(t):
    changed = shared = edge = clear = total = kept = 0
    for y in range(-6, 7):
        # Maximum |x| for each |y| on the integer ellipse, -1 for empty.
        r = (6, 5, 5, 3, 0, -1, -1)[abs(y)]
        assert all((abs(x) <= r) == (4*x*x + 9*y*y <= 144)
                   for x in range(-8, 9))
        for washed, width, inside in [(True, 9, r+1), (False, 8, max(r, 0))]:
            for stamped, n in [(True, inside), (False, width-inside)]:
                # Sixteenths of a millimetre. Group sites with identical paths.
                a = b = 4 if y >= 0 else 0
                if stamped and t >= 3:
                    a += 8
                if washed and t >= 7:
                    a //= 2
                    b //= 2
                for _ in range(8, min(t, 14)):
                    a = max(0, a-1)
                    b = max(0, b-1)
                if t >= 14:
                    a = b = 0
                assert a >= b
                changed += n * (a != b)
                shared += n * (b > 0)
                edge += n * (a > 0 and b == 0)
                clear += n * (a == 0)
                total += n * (a-b)
                kept += n * (a-b) * (b > 0)
    assert shared + edge + clear == 221
    return (changed, shared, edge, clear), total, kept


def test():
    root = Path(__file__).parent
    lines = (root/'results.txt').read_text().splitlines()[2:11]
    assert [int(s.split()[0]) for s in lines] == [2,3,7,8,10,12,13,14,16]
    for line in lines:
        t, record, mean, *rest = line.split()
        t = int(t)
        counts, total, kept = recount(t)
        assert record == str(int(3 <= t < 16))
        assert counts == tuple(map(int, rest[:4]))
        assert abs(Fraction(mean) - Fraction(total, 16*221)) <= Fraction(1, 2*10**9)
        if t == 10:
            assert (total, kept) == (360, 152)
            assert Fraction(total-kept, total) == Fraction(26, 45)
        if t == 12:
            assert (total, kept) == (252, 0)
        if t in (14, 16):
            assert total == 0


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
