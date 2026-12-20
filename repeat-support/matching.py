"""Count disjoint two-record groups at matched support. No measurements here."""
from fractions import Fraction
from itertools import combinations
from math import comb


def spread(a, b):
    """Exact ordering of the smallest common relative error for two rows."""
    if len(a) != 3 or len(b) != 3:
        raise ValueError('expected three bands')
    x, y = (tuple(map(Fraction, row)) for row in (a, b))
    if min(x+y) <= 0:
        raise ValueError('nonpositive measurement')
    quotients = [p/q for p, q in zip(x, y, strict=True)]
    return max(quotients)/min(quotients)


def endpoints(n):
    if type(n) is not int or not 2 <= n <= 5:
        raise ValueError('the counting formula requires groups of 2 to 5')
    return tuple(combinations(range(n), 2))


def polynomial(n, edges):
    """Counts of matchings with zero, one or two disjoint edges."""
    allowed = set(endpoints(n))
    degree = [0]*n
    for edge in edges:
        if edge not in allowed:
            raise ValueError('invalid or repeated edge')
        allowed.remove(edge)
        for v in edge:
            degree[v] += 1
    m = sum(degree)//2
    # Two distinct edges that meet have exactly one shared vertex.
    return 1, m, comb(m, 2)-sum(comb(d, 2) for d in degree)


def counts(groups, accepted):
    """Return counts with a fixed total, then fixed counts in each parent.

    Each input group is (number of records, observed number of pairs,
    edge costs in endpoints(n) order). Include parents with zero observed
    pairs. accepted is a predicate on individual costs.
    """
    groups = tuple(groups)
    for n, k, values in groups:
        if len(values) != len(endpoints(n)) or type(k) is not int or not 0 <= 2*k <= n:
            raise ValueError('inconsistent block')
    total = sum(k for n, k, values in groups)
    ways = [1]+[0]*total
    fixed = 1
    for n, k, values in groups:
        good = (e for e, v in zip(endpoints(n), values, strict=True) if accepted(v))
        local = polynomial(n, good)
        fixed *= local[k]
        ways = [sum(ways[j-i]*local[i] for i in range(min(2, j)+1))
                for j in range(total+1)]
    return ways[-1], fixed


def compare(groups, bound):
    """Rows are the two reference sets. Columns count lower, equal, higher maxima."""
    groups = tuple(groups)
    if not any(k for _, k, _ in groups):
        raise ValueError('no observed pairs')
    a = counts(groups, lambda x: x < bound)
    b = counts(groups, lambda x: x <= bound)
    c = counts(groups, lambda x: True)
    return tuple((s, t-s, u-t) for s, t, u in zip(a, b, c, strict=True))
