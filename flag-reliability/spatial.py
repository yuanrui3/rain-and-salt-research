"""Exact sign of a difference of sums of Euclidean lengths."""
from math import isqrt


def sign(x):
    return int(x>0)-int(x<0)


def radicals(a,b,d):
    """Sign of sqrt(a) - sqrt(b) - d on integer inputs."""
    if any(type(x) is not int for x in (a,b,d)) or min(a,b)<0:
        raise ValueError('need integer radicands and integer shift')
    if d<0:
        return -radicals(b,a,-d)
    # sqrt(b)+d is nonnegative, so square both sides. Isolate
    # 2*d*sqrt(b) and guard its comparison before squaring again.
    h = a-b-d*d
    return -1 if h<0 else sign(h*h-4*d*d*b)


def overlap(r,u,v):
    left = max(min(r,r+u),min(0,v))
    right = min(max(r,r+u),max(0,v))
    return -2*sign(u*v)*max(0,right-left)


def squared(r,u,v):
    if not len(r)==len(u)==len(v) or not r:
        raise ValueError('dimension mismatch')
    terms = tuple(zip(r,u,v,strict=True))
    if any(type(x) is not int for row in terms for x in row):
        raise ValueError('integer components required')
    norms = tuple(sum((a+i*b-j*c)**2 for a,b,c in terms)
                  for i,j in ((0,0),(1,0),(0,1),(1,1)))
    dot = sum(b*c for _,b,c in terms)
    a,b,c,d = norms
    result = radicals(a*d,b*c,dot)
    if len(r)==1 and result!=sign(overlap(r[0],u[0],v[0])):
        raise ArithmeticError('scalar sign disagreement')
    return norms,result


def enclosure(norms,bits):
    """Integer endpoints, both scaled by 2**bits."""
    if type(bits) is not int or bits<0 or len(norms)!=4:
        raise ValueError('bad enclosure request')
    low = high = 0
    for n,k in zip(norms,(1,-1,-1,1),strict=True):
        z = n << (2*bits)
        floor = isqrt(z)
        ceil = floor+int(floor*floor<z)
        low += k*(floor if k>0 else ceil)
        high += k*(ceil if k>0 else floor)
    return low,high


def widths(rows):
    if not rows or not rows[0] or any(len(r)!=len(rows[0]) for r in rows):
        raise ValueError('nonempty rectangular data required')
    positive = [sum(max(x,0) for x in r) for r in rows]
    negative = [sum(max(-x,0) for x in r) for r in rows]
    a = abs(sum(map(sum,rows)))
    b = sum(abs(sum(r)) for r in rows)
    d = sum(sum(map(abs,r)) for r in rows)
    return a,b,d,2*sum(map(min,positive,negative))
