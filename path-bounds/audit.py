"""Verify the serialized interval identities, signs and composition."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path

EPS = D('1e-14')
ROUND = D('3e-17')
COVERAGE = ('open', 'gated')
GROUPS = ('all', 'omit30', 'only30')
FITS = ('main', 'both', 'difference')
TERMS = ('C2', 'S2', 'squares', 'cross', 'D2')


def close(x, y):
    if abs(x-y) > ROUND:
        raise ValueError('inconsistent interval identity')


def audit(text):
    rows = text.splitlines()
    assert rows[0] == 'coverage subset fit term lower upper sign'
    pairs = {}
    for row in rows[1:]:
        *fields, a, b, sign = row.split()
        key = tuple(fields)
        assert key not in pairs
        lo, hi = pairs[key] = D(a), D(b)
        assert lo.is_finite() and hi.is_finite() and lo <= hi
        assert min(abs(lo-EPS), abs(hi+EPS)) > ROUND
        assert sign == ('negative' if hi < -EPS else 'positive' if lo > EPS else 'unresolved')
    assert set(pairs) == set(product(COVERAGE, GROUPS, FITS, TERMS))
    for mask, group, fit in product(COVERAGE, GROUPS, FITS):
        c, s, squares, cross, total = [pairs[mask, group, fit, t] for t in TERMS]
        assert total[0] == total[1]
        for u, v in zip(squares, reversed(cross)):
            close(u+v, total[0])
        assert c[0]+s[0] <= squares[0]+ROUND and c[1]+s[1] >= squares[1]-ROUND
        if fit != 'difference':
            assert min(c[0], s[0], total[0]) >= 0 and 2*squares[0]+ROUND >= total[0]
    for mask, group, term in product(COVERAGE, GROUPS, TERMS):
        low, high, diff = (pairs[mask, group, fit, term] for fit in FITS)
        for a, b, x in zip(reversed(low), high, diff):
            close(b-a, x)
    for mask, fit, term in product(COVERAGE, FITS, TERMS):
        by_group = [pairs[mask, group, fit, term] for group in GROUPS]
        for full, rest, one in zip(*by_group):
            close(full, (163*rest+one)/164)
    return pairs


def mutations(text):
    rows = text.splitlines()
    count = 0
    for i in range(1, len(rows)):
        original = rows[i].split()
        for j in (-3, -2, -1):
            changed = original.copy()
            changed[j] = 'wrong' if j == -1 else str(D(changed[j])+D('1e-10'))
            trial = rows[:i]+[' '.join(changed)]+rows[i+1:]
            try:
                audit('\n'.join(trial))
            except (AssertionError, ValueError):
                count += 1
            else:
                raise ValueError('accepted altered row '+str(i))
    return count


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    text = Path(__file__).with_name('results.txt').read_text(encoding='ascii')
    print('PASS', len(audit(text)), 'intervals and', mutations(text), 'rejected alterations')
