"""Exact arithmetic control on invented rainfall visits only."""
from fractions import Fraction
from itertools import permutations, product


def fit(rows):
    if len(rows) != 5 or any(len(row) != 3 for row in rows):
        raise ValueError("expected five triplets")
    visits = [sorted(map(Fraction, row)) for row in rows]
    ranges = [(min(col), max(col)) for col in zip(*visits)]
    radius = max(b-a for a, b in ranges)/2
    prediction = tuple((a+b)/2 for a, b in ranges)
    return radius, prediction


def exhaustive(rows):
    # Hold labels at the first visit fixed. For each assignment find
    # the largest within-tray distance among all pairs of visits.
    best = None
    count = 0
    for tail in product(*(permutations(row) for row in rows[1:])):
        visits = (rows[0], *tail)
        diameter = max(max(col)-min(col) for col in zip(*visits))
        if best is None or diameter < best:
            best = diameter
        count += 1
    assert count == 1296
    return Fraction(best)/2


def test():
    cases = [
        ([(1,2,4)]*5, 0),
        ([(1,1,3),(3,1,1),(1,3,1),(1,1,3),(1,3,1)], 0),
        ([(0,1,8),(8,1,0),(0,7,8),(1,0,8),(0,1,8)], 3),
        ([(0,1,1),(1,2,3),(5,0,1),(0,0,0),(1,0,0)], Fraction(5,2)),
    ]
    for rows, expected in cases:
        for scale, shift in [(1,0), (Fraction(3,10),Fraction(7,100))]:
            data = [tuple(scale*x+shift for x in row) for row in rows]
            radius, preds = fit(data)
            assert radius == expected*scale == exhaustive(data)
            assert max(abs(y-x) for row in data
                       for y,x in zip(sorted(row),preds)) == radius
    print("PASS 8 invented records, 10368 assignments and 8 midpoint witnesses")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    test()
