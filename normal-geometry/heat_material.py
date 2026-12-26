"""One-shot heat reconstruction and comparison against a common-output floor."""
from fractions import Fraction as Q


def reconstruct(x,n):
    if type(n)!=int or n<1 or not 0<=x<=1:
        raise ValueError('Invalid heat or level count')
    p,q = x.as_integer_ratio()
    j = min(n-1,p*n//q)
    assert Q(j,n)<=Q(x) and (Q(x)<Q(j+1,n) or x==1 and j==n-1)
    return j,float(Q(2*j+1,2*n))


def verdict(errors,bound):
    if len(errors)!=2 or min(errors)<0 or bound<=0:
        raise ValueError('Need two errors and a positive floor')
    gap = bound-max(errors)
    return max(errors)/bound,('unresolved' if abs(gap)<=1e-12 else 'below' if gap>0 else 'above')
