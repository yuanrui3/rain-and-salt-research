"""Exact code for the final clipped excess at every integer yield threshold."""
from functools import lru_cache
from math import comb


@lru_cache(None)
def partitions(n,p,d):
    # At most n parts, each at most p, total d.
    if d<0 or d>n*p:
        return 0
    if d==0:
        return 1
    return partitions(n,p-1,d)+partitions(n-1,p,d-p)


def validate(n,p,c):
    if any(type(x)!=int for x in (n,p,c)) or min(n,p)<0 or c<=0:
        raise ValueError('Expected nonnegative size and peak limit, positive cap')


def groups(n,p,c):
    validate(n,p,c)
    for m in range(p+1):
        low = 0 if m==0 else max(0,c-n)
        for d in range(low,min(c,n*(p-m)+1)):
            size = partitions(n,p-m,d)
            if size:
                yield m,d,size


def count(n,p,c):
    validate(n,p,c)
    if c>=n*p:
        return comb(n+p,n)
    return sum(size for m,d,size in groups(n,p,c))


def responses(values,p,c):
    validate(len(values),p,c)
    if any(type(x)!=int or not 0<=x<=p for x in values):
        raise ValueError('Pressure outside alphabet')
    return tuple(min(c,sum(max(0,x-t) for x in values)) for t in range(p+1))


def encode(values,p,c):
    y = responses(values,p,c)
    n = len(values)
    if c>=n*p:
        return sum(comb(x+i,i+1) for i,x in enumerate(sorted(values)))
    first = next(t for t,a in enumerate(y) if a<c)
    rank = 0
    for m,d,size in groups(n,p,c):
        if m==first and d==y[first]:
            break
        rank += size
    else:
        raise ArithmeticError('No admissible group')
    for k in range(p-m,0,-1):
        for _ in range(values.count(m+k)):
            rank += partitions(n,k-1,d)
            d -= k
            n -= 1
    assert d==0
    return rank


def decode(rank,n,p,c):
    """Return a consistent multiset, without reconstructing chronology."""
    validate(n,p,c)
    if type(rank)!=int or rank<0:
        raise ValueError('Invalid rank')
    if c>=n*p:
        if rank>=comb(n+p,n):
            raise ValueError('Unused rank')
        out = []
        upper = n+p-1
        for i in range(n,0,-1):
            while comb(upper,i)>rank:
                upper -= 1
            rank -= comb(upper,i)
            out.append(upper-i+1)
            upper -= 1
        assert rank==0
        return tuple(out)
    for m,d,size in groups(n,p,c):
        if rank<size:
            break
        rank -= size
    else:
        raise ValueError('Unused rank')
    out = []
    k = p-m
    while d:
        skip = partitions(n,k-1,d)
        if rank<skip:
            k -= 1
        else:
            rank -= skip
            out.append(m+k)
            d -= k
            n -= 1
    assert rank==0
    return tuple(out+[m]*n)


def merge(left,right,p,c):
    # Arguments are (rank, tick count). Both windows use the same p and c.
    a = decode(*left,p,c)
    b = decode(*right,p,c)
    return encode(a+b,p,c),len(a)+len(b)


if __name__=='__main__':
    for n,p in [(4,8),(32,16),(32,255)]:
        for cap in (1,16,64,67,68,n*p):
            number = count(n,p,cap)
            print(n,p,cap,number,(number-1).bit_length())
