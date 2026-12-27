"""Exact counts and sampling resolution when the yield may be fractional."""
from yield_archive import validate,partitions
from math import comb


def subdivisions(n,p,c):
    validate(n,p,c)
    if p==0 or n<2:
        return 1
    slack = max(1,c-(n-1)*(p-1))
    return (n-1)//slack+1


def real_count(n,p,c):
    validate(n,p,c)
    if c>=n*p:
        return comb(n+p,n)
    total = 0
    for m in range(p+1):
        for d in range(0 if m==0 else max(0,c-n),min(c,n*(p-m)+1)):
            if m==0:
                total += partitions(n,p,d)
                continue
            if m==p:
                # d = 0. At least c entries must equal p.
                total += n-c+1
                continue
            for h in range(min(d,n)+1):
                positive = partitions(h,p-m-1,d-h)
                total += positive*(n-max(h,c-d)+1)
    return total


def collision(n,p,c):
    if subdivisions(n,p,c)==1:
        raise ValueError('Integer samples suffice')
    left = min(c-1,(n-1)*(p-1))
    common = []
    for _ in range(n-1):
        digit = min(p-1,left)
        left -= digit
        common.append(1+digit)
    assert left==0
    return tuple(common+[0]),tuple(common+[1])


def recover(n,p,c,query):
    """Return an exact evaluator using integer queries and at most one extra."""
    from fractions import Fraction as Q
    validate(n,p,c)
    y = tuple(Q(query(t)) for t in range(p+1))
    if any(v.denominator!=1 or not 0<=v<=c for v in y) or y[-1]!=0:
        raise ValueError('Invalid integer observations')
    m = next(i for i,v in enumerate(y) if v<c)
    if m:
        minimum = c-y[m]
        h = y[m]-y[m+1] if m<p else 0
        low = max(minimum,h)
        if low>n:
            raise ValueError('Impossible boundary slope')
        k = n if low==n else (Q(query(m-Q(1,n)))-y[m])*n
        if k.denominator!=1 or not low<=k<=n:
            raise ValueError('Invalid boundary query')
    def evaluate(t):
        if type(t) not in (int,Q) or not 0<=t<=p:
            raise ValueError('Use an exact threshold in range')
        if t==p:
            return Q(0)
        if t<m:
            return min(c,y[m]+(m-t)*k)
        j = int(t)
        return y[j]+(t-j)*(y[j+1]-y[j])
    return evaluate
