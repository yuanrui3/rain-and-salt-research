"""Certified endpoints and reconstruction values for a right-closed table."""
from fractions import Fraction as Q


ZERO = (Q(0),Q(0))
ONE = (Q(1),Q(1))


def point(x):
    if type(x) not in (int,Q) or not 0<=x<=1:
        raise ValueError('Expected an exact unit fraction')
    return Q(x),Q(x)


def validate(pair):
    a,b = pair
    point(a)
    point(b)
    if a>b:
        raise ValueError('Inverted interval')


def order(x,y):
    # Non-singleton equality requires a reference to the very same boundary.
    # Identical numerical enclosures from different computations do not suffice.
    if x is y or x[0]==x[1]==y[0]==y[1]:
        return 0
    if x[1]<y[0]:
        return -1
    if x[0]>y[1]:
        return 1
    raise ArithmeticError('Cannot certify order')


def quantize(pair,bits):
    validate(pair)
    if bits is None:
        return pair
    if type(bits)!=int or bits<1:
        raise ValueError('Expected positive bit count')
    m = (1<<bits)-1
    lo,hi = [int(m*x+Q(1,2)) for x in pair]
    if lo!=hi:
        raise ArithmeticError('Cannot certify rounding')
    return point(Q(lo,m))


def packed_bytes(n,bits):
    if type(n)!=int or n<1 or type(bits)!=int or bits<1:
        raise ValueError('Invalid table size')
    return ((2*n-1)*bits+7)//8


def ideal(cuts,blocks):
    edges = [ZERO,*cuts,ONE]
    for left,right in zip(edges,edges[1:]):
        validate(right)
        if order(left,right)!=-1:
            raise ValueError('Unordered reference')
    cursor = 0
    out = []
    for i,centers,j in blocks:
        if i!=cursor or j<i or j>len(cuts) or len(set(centers))!=1:
            raise ValueError('Invalid block')
        k = centers[0]
        if not 0<=k<=len(cuts):
            raise ValueError('Invalid representative')
        mid = tuple((x+y)/2 for x,y in zip(edges[k],edges[k+1],strict=True))
        if order(edges[k],mid)!=-1 or order(mid,edges[k+1])!=-1:
            raise ArithmeticError('Cannot certify midpoint')
        out.append((edges[j+1],mid))
        cursor = j+1
    if cursor!=len(edges)-1:
        raise ValueError('Incomplete partition')
    return out


def convert(records,edge_bits,center_bits):
    return [(quantize(edge,edge_bits),quantize(h,center_bits)) for edge,h in records]


def active(records):
    """Indices selected by some heat, including an initial singleton if present."""
    previous = ZERO
    indices = []
    for i,(edge,h) in enumerate(records):
        validate(edge)
        validate(h)
        cmp = order(previous,edge)
        if cmp>0:
            raise ValueError('Unordered table')
        if i==0 or cmp<0:
            indices.append(i)
        previous = edge
    if order(previous,ONE)!=0:
        raise ValueError('Uncovered heat')
    return indices
