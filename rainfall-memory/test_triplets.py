"""Invented geometry and exact tests. No downloaded observations."""
from fractions import Fraction as Q
from itertools import combinations_with_replacement

from triplets import assignments, cover, solve


def check_cover():
    cases = 0
    for points in combinations_with_replacement(range(7), 6):
        radius, centers, witness = cover(points)
        # Enumerate two cuts in the sorted observations, allowing empty blocks.
        diam = min(max((block[-1]-block[0] if block else 0)
                       for block in (points[:i], points[i:j], points[j:]))
                   for i, j in combinations_with_replacement(range(7), 2))
        assert 2*radius == diam
        assert max(min(abs(x-c) for c in centers) for x in points) == radius
        if radius:
            assert set(witness) <= set(points) and len(witness) == 4
            assert min(b-a for a,b in zip(witness, witness[1:])) == diam
        else:
            assert not witness
        cases += 1
    return cases


def scores(rows):
    weak, best = solve(rows)
    return tuple(pair[0] for pair in weak), best[0][0], best[1][0]


def test():
    assert [len(assignments(range(i))) for i in (1,2,3)] == [1,6,6]
    assert [len(assignments(range(i), True)) for i in (1,2,3)] == [1,2,1]
    full = [(1,1), (11,2), (21,3)]
    flip = [(1,3), (11,2), (21,1)]
    # Marginal scalar values agree perfectly. Each proposed common assignment
    # must fail in at least one channel.
    data = [full, full, flip, full, full]
    assert scores(data) == ((0,0),(0,1),(0,10))
    shuffled = [list(reversed(row))+[row[0]]*37 for row in reversed(data)]
    assert scores(shuffled) == scores(data)
    assert scores([full]*5) == ((0,0),)*3
    # One pair missing. A free cover can ignore the unused third prediction.
    # Complete coverage must repeat a reported pair instead.
    short = full[:-1]
    assert scores([full,short,short,short,short]) == ((0,0),(5,Q(1,2)),(Q(1,2),5))
    assert scores([short]*5) == ((0,0),)*3
    single = [[(Q(i,10),Q(20+i,20))] for i in range(5)]
    assert scores(single) == ((Q(1,20),Q(1,40)),(Q(1,5),Q(1,10)),(Q(1,10),Q(1,5)))
    for invalid in (data[:-1], data+[short], [[]]+data[1:],
                    [full+[(3,4)]]+data[1:], [[("NaN",1)]]+data[1:]):
        try:
            solve(invalid)
        except ValueError:
            continue
        raise AssertionError("invalid input accepted")
    print("PASS", check_cover(), "scalar multisets, joint witnesses, repeats and malformed data")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    test()
