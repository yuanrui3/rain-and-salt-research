"""Invented inputs only. No files, sensor values or remote data."""
from fractions import Fraction as Q
from itertools import permutations
from random import Random

from shape import Group, witness


def test():
    for rows in ([(5,3,7)], [(1,2,3),(2,4,6),(9,18,27)]):
        group = Group(rows)
        assert group.bracket() == (0,0)
        assert group.strongest == 1
        assert witness(group.rows,0)[0][0] == 1

    # A fourfold spread of one band ratio requires R=2, or delta=1/3.
    pair = Group([(1,1,1),(4,1,1)])
    assert pair.cycle == (0,1)
    assert pair.check(Q(1,3)) == 'fits'
    assert pair.check(Q(1,3)-Q(1,10**12)) == 'pair'
    assert pair.bracket() == (333333,333334)

    # Each pair product is eight, whereas the triangle product is 64.
    triangle = [(4,1,2),(2,4,1),(1,2,4)]
    example = Group(triangle)
    assert example.products == (8,8,8,64,8)
    assert example.check(Q(1,2)) == 'triangle'
    assert example.check(Q(3,5)) == 'fits'
    assert example.bracket() == (599999,600000)
    for p in permutations(range(3)):
        rows = [tuple(row[i] for i in p) for row in reversed(triangle)]
        assert Group(rows).check(Q(1,2)) == 'triangle'
    repeated = Group(triangle+triangle)
    assert all(i < 3 for i in repeated.source.values())
    assert Group([(1,1,1),(10**18,1,1)]).bracket() == (999999,1000000)
    for bad in ([], [(1,2)], [(0,1,2)], [(-1,2,3)], [(1,2,3,4)]):
        try:
            Group(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid shape')
    for invalid in (1, -1, Q(101,100)):
        for method in (lambda d: example.decision(d), lambda d: witness(example.rows,d)):
            try:
                method(invalid)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid tolerance')

    rng = Random(801)
    for _ in range(80):
        rows = [[rng.randint(1,100) for _ in range(3)] for _ in range(rng.randint(1,9))]
        gains = [Q(rng.randint(1,9),rng.randint(1,9)) for _ in rows]
        a = Group(rows)
        b = Group([[v*g for v in y] for y,g in zip(rows,gains,strict=True)])
        assert a.products == b.products and a.bracket() == b.bracket()
        for d in (0, Q(1,100), Q(1,20), Q(1,10), Q(rng.randint(0,99),100)):
            assert a.check(d) == b.check(d)
    print('PASS singleton, constant shape, equality, triangle, rescaling and 80 invented groups')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
