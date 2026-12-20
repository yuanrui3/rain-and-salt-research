"""Stationary values of a symmetric quadratic on a small closed simplex."""
from fractions import Fraction as Q
from itertools import combinations


def solve(matrix,rhs):
    """Gauss-Jordan solve, returning None for a singular square matrix."""
    rows = [list(map(Q,row))+[Q(b)] for row,b in zip(matrix,rhs,strict=True)]
    for j in range(len(rows)):
        pivot = next((i for i in range(j,len(rows)) if rows[i][j]),None)
        if pivot is None:
            return None
        rows[j],rows[pivot] = rows[pivot],rows[j]
        rows[j] = [x/rows[j][j] for x in rows[j]]
        for i,row in enumerate(rows):
            if i!=j and row[j]:
                rows[i] = [x-row[j]*y for x,y in zip(row,rows[j])]
    return [r[-1] for r in rows]


def evaluate(g,w):
    return sum(u*v*c for u,row in zip(w,g,strict=True)
               for v,c in zip(w,row,strict=True))


def extrema(matrix):
    g = [tuple(map(Q,row)) for row in matrix]
    n = len(g)
    if n<1 or any(len(row)!=n for row in g) or g!=list(zip(*g)):
        raise ValueError('nonempty symmetric matrix required')
    hits = []
    singular = 0
    for k in range(1,n+1):
        for support in combinations(range(n),k):
            lhs = [[g[i][j] for j in support]+[-1] for i in support]
            lhs.append([1]*k+[0])
            result = solve(lhs,[0]*k+[1])
            if result is None:
                singular += 1
                continue
            if min(result[:-1])<=0:
                continue
            w = [Q(0)]*n
            for i,x in zip(support,result[:-1],strict=True):
                w[i] = x
            assert sum(w)==1 and result[-1]==evaluate(g,w)
            hits.append((result[-1],tuple(w)))
    # min and max retain the first equal value in support traversal order.
    return (min(hits,key=lambda pair:pair[0]),max(hits,key=lambda pair:pair[0]),
            singular,len(hits))
