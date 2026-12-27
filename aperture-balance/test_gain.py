"""Independently intersect intervals for correction A / correction B."""
from fractions import Fraction as F
from pathlib import Path
from gain import load, status, threshold, table, rounded, BUDGETS


def feasible(rs, bound, e):
    left = [(1-e)/(1+e)]
    right = [(1+e)/(1-e)]
    for r in rs:
        left.append(F(95,105)/r)
        right.append(bound*F(105,95)/r)
    return max(left) <= min(right)


def check(root, prose):
    rs,cases = load(root)
    assert rs[0] > rs[1] > rs[2] > 1
    for r in rs:
        for c in (F(49,50), F(51,50)):
            assert (r.numerator*c)/(r.denominator*c) == r
    count = 0
    for lo,hi in cases.values():
        for group in [rs,*[(r,) for r in rs]]:
            for bound in (lo,hi):
                t = threshold(group,bound)
                assert feasible(group,bound,t)
                if t:
                    assert not feasible(group,bound,t-F(1,10**12))
                assert F(rounded(t,False)) <= 100*t <= F(rounded(t,True))
            for e in BUDGETS:
                # The upper bound supplies a necessary test. The lower
                # construction supplies a sufficient test via diffuse mixing.
                expected = ('F' if feasible(group,lo,e) else
                            '?' if feasible(group,hi,e) else 'E')
                assert status(group,lo,hi,e) == expected
                count += 1
    assert count == 84
    actual = [s for s in prose.splitlines() if s.startswith('| ')][1:]
    assert actual == list(table(root))
    print('PASS',count,'decisions, 56 endpoint checks and seven rows')


if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    check(here.parent,(here/'Gain.md').read_text())
