"""Exact feasibility of a shared monotone response with per-row scale and offset."""
from fractions import Fraction as Q


def constraints(rows, t):
    if not rows or not 0 <= t < 1:
        raise ValueError("empty input or invalid tolerance")
    k = len(rows[0])-1
    if k < 1 or any(len(r)!=k+1 or min(r)<=0 for r in rows):
        raise ValueError("positive rectangular rows required")
    keep = [r for r in rows if max(r)*(1-t)>min(r)*(1+t)]
    n = k+2*len(keep)
    A = []
    for i,r in enumerate(keep):
        for j,v in enumerate(r):
            for sign in (1,-1):
                row = [sign]*j+[0]*(n-j)
                row[k+2*i] = -sign*v*(1+sign*t)
                row[k+2*i+1] = sign
                A.append(row)
    c = [1]*k+[0]*(n-k)
    return A+[c], c


def solve(rows, t):
    A,c = constraints(rows,t)
    n,m = len(c),len(A)
    # Last inequality caps the objective. All other right sides vanish.
    table = [list(map(Q,r))+[Q(i==j) for j in range(m)]+[Q(i==m-1)]
             for i,r in enumerate(A)]
    obj = list(map(Q,c))+[Q(0)]*(m+1)
    basis = list(range(n,n+m))
    seen = set()
    while True:
        key = tuple(sorted(basis))
        assert key not in seen
        seen.add(key)
        j = next((j for j,v in enumerate(obj[:-1]) if v>0),None)
        if j is None:
            break
        _,_,p = min((r[-1]/r[j],basis[i],i) for i,r in enumerate(table) if r[j]>0)
        pivot = [x/table[p][j] for x in table[p]]
        def clear(r):
            return [x-r[j]*y if y else x for x,y in zip(r,pivot)] if r[j] else r
        obj = clear(obj)
        table = [pivot if i==p else clear(r) for i,r in enumerate(table)]
        basis[p] = j
    assert obj[-1] in (0,-1)
    if not obj[-1]:
        return False, [-x for x in obj[n:-1]]
    x = [Q(0)]*n
    for i,r in zip(basis,table):
        if i<n:
            x[i] = r[-1]
    return True,x
