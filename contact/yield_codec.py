"""Dense integer ranks for clipped curves on the entire real threshold interval."""
from bisect import bisect_right
from functools import lru_cache
import yield_archive as integer


def groups(n,p,c,m):
    # At threshold m use k slots for readings at least m. Values in the
    # other n-k slots are unobservable. Use zero to fill them when decoding.
    for k in range(n if not m else 1,n+1):
        start = 0 if not m else max(0,c-k)
        for d in range(start,min(c,k*(p-m)+1)):
            yield k,d,integer.partitions(k,p-m,d)


@lru_cache(8)
def prefix(n,p,c):
    # In each group no part can exceed c-1. Once the pressure bound reaches
    # this value the group counts no longer change with the bound.
    cumulative = [0]
    previous = None
    for m in range(p+1):
        if m<2 or p-m<c-1:
            previous = sum(size for k,d,size in groups(n,p,c,m))
        cumulative.append(cumulative[-1]+previous)
    return tuple(cumulative)


def count(n,p,c):
    integer.validate(n,p,c)
    if c>=n*p:
        return integer.count(n,p,c)
    return prefix(n,p,c)[-1]


def encode(x,p,c):
    n = len(x)
    integer.validate(n,p,c)
    if c>=n*p:
        return integer.encode(x,p,c)
    y = integer.responses(x,p,c)
    m = next(j for j,v in enumerate(y) if v<c)
    k = sum(v>=m for v in x)
    rank = prefix(n,p,c)[m]
    for slots,d,size in groups(n,p,c,m):
        if (slots,d)==(k,y[m]):
            break
        rank += size
    else:
        raise ArithmeticError('Invalid class')
    for value in sorted(x,reverse=True):
        if value<=m:
            break
        rank += integer.partitions(slots,value-m-1,d)
        d -= value-m
        slots -= 1
    assert d==0
    return rank


def decode(rank,n,p,c):
    integer.validate(n,p,c)
    if c>=n*p:
        return integer.decode(rank,n,p,c)
    starts = prefix(n,p,c)
    if type(rank)!=int or not 0<=rank<starts[-1]:
        raise ValueError('Rank outside archive')
    m = bisect_right(starts,rank)-1
    rank -= starts[m]
    for k,d,size in groups(n,p,c,m):
        if rank<size:
            break
        rank -= size
    else:
        raise ArithmeticError('Invalid class')
    out = []
    upper = min(d,p-m)
    while d:
        skip = integer.partitions(k-len(out),upper-1,d)
        if rank<skip:
            upper -= 1
        else:
            rank -= skip
            out.append(m+upper)
            d -= upper
            upper = min(upper,d)
    assert rank==0
    return tuple(out+[m]*(k-len(out))+[0]*(n-k))


def merge(first,second,p,c):
    a,b = (decode(*pair,p,c) for pair in (first,second))
    return encode(a+b,p,c),len(a)+len(b)


def pack(windows,n,p,c):
    """Concatenate equal-width real-threshold ranks. Supply dimensions externally."""
    width = (count(n,p,c)-1).bit_length()
    out = bytearray()
    bits = used = 0
    for x in windows:
        if len(x)!=n:
            raise ValueError('Window length mismatch')
        bits |= encode(x,p,c)<<used
        used += width
        while used>=8:
            out.append(bits&255)
            used -= 8
            bits >>= 8
    if used:
        out.append(bits)
    return bytes(out)


def lookup(data,index,windows,n,p,c):
    """Read one rank from trusted input. No validation of other ranks."""
    if type(data)!=bytes or type(windows)!=int or windows<0:
        raise ValueError('Invalid stream parameters')
    if type(index)!=int or not 0<=index<windows:
        raise IndexError('Missing window')
    width = (count(n,p,c)-1).bit_length()
    length = width*windows
    if len(data)!=(length+7)//8 or (length%8 and data[-1]>>(length%8)):
        raise ValueError('Invalid stream length or padding')
    byte,shift = divmod(width*index,8)
    word = int.from_bytes(data[byte:byte+(width+shift+7)//8],'little')
    return decode((word>>shift)&((1<<width)-1),n,p,c)
