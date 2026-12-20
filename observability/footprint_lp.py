"""Small exact certificates for changes of spatial or temporal measurement support."""
from fractions import Fraction as Q
from itertools import combinations


def number(x):
    if type(x) not in (int,Q):
        raise ValueError('use integers or explicit rational numbers')
    return Q(x)


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def neg(a):
    return tuple(-v for v in a)


def constraints(n,ceiling,edges,readings):
    """Use one unknown per distinct point. Edges give absolute difference limits."""
    if type(n)!=int or n<1:
        raise ValueError('invalid dimension')
    cap = number(ceiling)
    if cap<0:
        raise ValueError('negative cap')
    eye = [tuple(Q(i==j) for j in range(n)) for i in range(n)]
    rows = []
    for v in eye:
        rows.extend([(v,cap),(neg(v),Q(0))])
    for i,j,limit in edges:
        if any(type(k)!=int or not 0<=k<n for k in (i,j)) or i==j or number(limit)<0:
            raise ValueError('invalid edge')
        row = tuple(x-y for x,y in zip(eye[i],eye[j]))
        rows.extend([(row,Q(limit)),(neg(row),Q(limit))])
    for weights,lower,upper in readings:
        row = tuple(map(number,weights))
        lo,hi = number(lower),number(upper)
        if len(row)!=n or min(row)<0 or sum(row)!=1 or not 0<=lo<=hi<=cap:
            raise ValueError('invalid observation')
        rows.extend([(row,hi),(neg(row),-lo)])
    return tuple(rows)


def solve(matrix,rhs):
    """Solve a square rational system. Return None for dependent rows."""
    a = [list(row)+[value] for row,value in zip(matrix,rhs,strict=True)]
    n = len(a)
    for j in range(n):
        pivot = next((i for i in range(j,n) if a[i][j]),None)
        if pivot is None:
            return None
        a[j],a[pivot] = a[pivot],a[j]
        scale = a[j][j]
        a[j] = [x/scale for x in a[j]]
        for i in range(n):
            if i!=j and a[i][j]:
                mult = a[i][j]
                a[i] = [x-mult*y for x,y in zip(a[i],a[j])]
    return tuple(row[-1] for row in a)


def certify(rows,c,proof):
    """Check a feasible field and nonnegative upper bound without a solver."""
    c = tuple(map(number,c))
    x,w = (tuple(map(number,values)) for values in proof)
    rows = tuple((tuple(map(number,v)),number(b)) for v,b in rows)
    if len(x)!=len(c) or len(w)!=len(rows) or any(t<0 for t in w):
        raise ValueError('invalid proof dimensions or negative multiplier')
    if any(dot(a,x)>b for a,b in rows):
        raise ValueError('infeasible point')
    normal = tuple(sum(t*a[j] for t,(a,b) in zip(w,rows)) for j in range(len(c)))
    if normal!=tuple(c) or sum(t*b for t,(a,b) in zip(w,rows))!=dot(c,x):
        raise ValueError('no matching upper bound')
    return dot(c,x)


def endpoints(rows,objective):
    """Return (minimum,maximum) and proofs for the negated and original objectives."""
    c = tuple(map(number,objective))
    if not c or not rows or any(len(a)!=len(c) for a,_ in rows):
        raise ValueError('invalid objective')
    proofs = [None,None]
    seen = False
    for subset in combinations(range(len(rows)),len(c)):
        active = [rows[k] for k in subset]
        a,b = zip(*active)
        x = solve(a,b)
        if x is None or any(dot(v,x)>bound for v,bound in rows):
            continue
        seen = True
        for j,target in enumerate((neg(c),c)):
            if proofs[j] is not None:
                continue
            y = solve(zip(*a),target)
            if min(y)<0:
                continue
            w = [Q(0)]*len(rows)
            for k,v in zip(subset,y):
                w[k] = v
            proofs[j] = (x,tuple(w))
        if None not in proofs:
            lo = -certify(rows,neg(c),proofs[0])
            hi = certify(rows,c,proofs[1])
            return (lo,hi),tuple(proofs)
    if seen:
        raise ArithmeticError('missing certificate on a feasible bounded polytope')
    raise ValueError('no common field')
