"""Independent enumeration by eliminating the last weight and using determinants."""
from fractions import Fraction as Q
from math import lcm


def det(a):
    """Integer determinant with exact divisions after each pivot."""
    n = len(a)
    b = [r.copy() for r in a]
    previous,sign = 1,1
    for j in range(n-1):
        if not b[j][j]:
            pivot = next((i for i in range(j+1,n) if b[i][j]),None)
            if pivot is None:
                return 0
            b[j],b[pivot] = b[pivot],b[j]
            sign = -sign
        for i in range(j+1,n):
            for k in range(j+1,n):
                q,r = divmod(b[i][k]*b[j][j]-b[i][j]*b[j][k],previous)
                assert not r
                b[i][k] = q
        previous = b[j][j]
    return sign*b[-1][-1] if n else 1


def audit(g):
    n = len(g)
    assert n and all(len(row)==n for row in g)
    den = lcm(*(v.denominator for row in g for v in row))
    a = [[int(den*v) for v in row] for row in g]
    assert all(a[i][j]==a[j][i]==den*g[i][j] for i in range(n) for j in range(n))
    hits = []
    singular = 0
    for bits in range(1,1<<n):
        support = tuple(i for i in range(n) if bits>>i & 1)
        *ids,z = support
        matrix = [[a[i][j]-a[z][j]-a[i][z]+a[z][z] for j in ids] for i in ids]
        rhs = [a[z][z]-a[i][z] for i in ids]
        base = det(matrix)
        if not base:
            singular += 1
            continue
        numerators = [det([row[:i]+[v]+row[i+1:] for row,v in zip(matrix,rhs)])
                      for i in range(len(ids))]
        numerators.append(base-sum(numerators))
        if any(v*base<=0 for v in numerators):
            continue
        w = [Q(0)]*n
        for i,v in zip(support,numerators,strict=True):
            w[i] = Q(v,base)
        assert sum(w)==1 and min(w)>=0
        slopes = {sum(w[j]*g[i][j] for j in support) for i in support}
        score, = slopes
        hits.append((score,len(support),support,tuple(w)))
    best = min(hits)
    worst = min(hits,key=lambda s:(-s[0],s[1],s[2]))
    return (best[0],best[3]),(worst[0],worst[3]),singular,len(hits)
