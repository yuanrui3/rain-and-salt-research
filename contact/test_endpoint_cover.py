"""Invented interval families only. No probe data."""
from fractions import Fraction as Q
from endpoint_cover import segments, projection, gap, uncovered


def test():
    half = Q(1,2)
    diagonal = ((0,0),(1,1))
    full = ((0,1),(0,1))
    assert segments([(0,1)]) == [diagonal]
    assert segments([(0,1),(1,1)]) == [diagonal,full]
    assert segments([(0,-1),(1,-1)]) == [diagonal,full]
    assert segments([(0,1),(1,-1)]) == [diagonal,((0,1),(half,half))]
    assert gap([(0,half),(half,1)]) is None
    assert gap([(0,0),(half,half),(1,1)]) == Q(1,4)
    assert gap([]) == half
    assert projection(diagonal,full) == (0,1)
    assert projection(full,diagonal) is None
    assert projection(diagonal,((half,half),(half,half))) == (half,half)

    # One family of width-1/4 intervals is covered by two fixed intervals.
    # Neither covers it alone. The projected intervals touch only at 1/2.
    line = ((0,Q(1,4)), (half,Q(3,4)))
    left = ((0,half),(0,half))
    right = ((Q(1,4),Q(3,4)),(Q(1,4),Q(3,4)))
    assert projection(line,left) == (0,half)
    assert projection(line,right) == (half,1)
    assert uncovered([line],[left,right]) is None
    assert uncovered([line],[left]) is not None
    assert uncovered([line],[right]) is not None
    assert uncovered([left,diagonal],[right,diagonal]) == (0,half)
    assert uncovered([right,diagonal],[left,diagonal]) == right[0]
    for cases in ([],[(1,0)]):
        try:
            segments(cases)
        except ValueError:
            continue
        raise AssertionError('unsupported scalar observations accepted')
    from cover_eliminate import lines, is_covered_by, eliminate, contains
    from itertools import product
    functions = list(product((0,1),(-2,-1,1,2)))
    for a,b in product(functions,repeat=2):
        assert lines([a,b]) == segments([a,b])
    sets = [[diagonal], [line], [left,right], [right], [full], [left,diagonal]]
    for first, second in product(sets,repeat=2):
        witness = uncovered(first,second)
        assert (witness is None) == is_covered_by(first,second)
        if witness is not None:
            assert not any(contains(s,witness) for s in second)
        for s,t in product(first,second):
            assert projection(s,t) == eliminate(s,t)
    import random
    rng = random.Random(221)
    for _ in range(60):
        models = [[(Q(rng.randint(-4,4),3),Q(rng.choice([-3,-2,1,4]),2))
                   for _ in range(3)] for _ in range(2)]
        first, second = [segments(rows) for rows in models]
        assert [first,second] == [lines(rows) for rows in models]
        for s,t in product(first,second):
            assert projection(s,t) == eliminate(s,t)
        witness = uncovered(first,second)
        assert is_covered_by(first,second) == (witness is None)
        if witness is not None:
            x,y = witness
            assert any(a+b*x == c+d*y for (a,b),(c,d) in product(models[0],repeat=2))
            assert not any(contains(s,witness) for s in second)
    print('PASS containment tests with points, sign changes, gaps and touching covers')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
