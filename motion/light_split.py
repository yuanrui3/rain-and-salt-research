"""Exact design check for two distinct nonzero three-lamp binary patterns."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product


def dot(a, b):
    return sum(i*j for i, j in zip(a, b, strict=True))


def witness(a, b, query):
    aa, ab, bb = dot(a, a), dot(a, b), dot(b, b)
    aq, bq = dot(a, query), dot(b, query)
    det = aa*bb - ab*ab
    if not det:
        raise ValueError('independent rows required')
    x = Fraction(aq*bb - bq*ab, det)
    y = Fraction(bq*aa - aq*ab, det)
    residual = tuple(q - x*i - y*j for i, j, q in zip(a, b, query, strict=True))
    if not any(residual):
        return (x, y), None
    # Orthogonal residual has nonzero inner product with the query.
    # Split into positive and negative parts to get feasible responses.
    return None, tuple(tuple(max(0, sign*r) for r in residual) for sign in (1, -1))


def designs():
    rows = [r for r in product((0, 1), repeat=3) if any(r)]
    for a, b in combinations(rows, 2):
        for q in rows:
            if q != a and q != b:
                yield a, b, q


def summarize():
    counts = Counter()
    gains = []
    for a, b, q in designs():
        novel = any(k and not (i or j) for i, j, k in zip(a, b, q))
        coeff, _ = witness(a, b, q)
        counts[novel, coeff is not None] += 1
        if coeff is not None:
            gains.append(sum(map(abs, coeff)))
    return counts, max(gains)


if __name__ == '__main__':
    print(summarize())
