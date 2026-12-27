"""Packed single-interval state for reproducing only the future byte."""
from quiet_future import refine
from quiet_storage import advance


def quotient(b):
    labels = list(refine(b))[-1]
    n = labels[-1]+1
    width = 1 if n<=256 else 2
    boundary = labels[1<<(b-1)]
    rows = [None]*n
    for x,c in enumerate(labels):
        row = tuple(labels[advance(x,g)] for g in (0,1<<b))
        assert (c>=boundary)==(2*x>=1<<b)
        assert rows[c] in (None,row)
        rows[c] = row
    data = boundary.to_bytes(2,'little')+b''.join(
        y.to_bytes(width,'little') for row in rows for y in row)
    return labels,n,data


def pack(values,n):
    k = (n-1).bit_length()
    result = bytearray()
    pending = size = 0
    for value in values:
        if not 0<=value<n:
            raise ValueError('class out of range')
        pending |= value<<size
        size += k
        while size>=8:
            result.append(pending&255)
            size -= 8
            pending >>= 8
    if size:
        result.append(pending)
    return bytes(result)


def unpack(data,count,n):
    k = (n-1).bit_length()
    if count<0 or (count*k+7)//8!=len(data):
        raise ValueError('invalid field length')
    pending = size = pos = 0
    for _ in range(count):
        while size<k:
            pending |= data[pos]<<size
            pos += 1
            size += 8
        c = pending&((1<<k)-1)
        if c>=n:
            raise ValueError('invalid class')
        yield c
        size -= k
        pending >>= k
    if pending:
        raise ValueError('nonzero padding')


def update(field,count,n,table,goal):
    w = 1 if n<=256 else 2
    if goal not in (0,1) or len(table)!=2+2*n*w:
        raise ValueError('invalid goal or table size')
    def transition(c):
        i = 2+(2*c+goal)*w
        return int.from_bytes(table[i:i+w],'little')
    return pack((transition(c) for c in unpack(field,count,n)),n)


def sizes(b,m,k,cost):
    return ((b+1)*m+7)//8,(k*m+7)//8+cost


def first(b,k,cost):
    # For a fixed remainder mod 8, each group saves b+1-k bytes.
    def candidate(r):
        raw,packed = sizes(b,r,k,cost)
        return r+8*max(0,1+(packed-raw)//(b+1-k))
    return min(map(candidate,range(8)))


def report():
    for b in (3,12):
        labels,n,data = quotient(b)
        k = (n-1).bit_length()
        cost = len(data)
        full = cost+len(labels)*(1 if n<=256 else 2)
        pair = next(i for i in range(1,len(labels)) if labels[i]==labels[i-1])
        print(b,n,k,2*n,cost,full,first(b,k,cost),first(b,k,full),pair-1,pair)
        for m in (4096,65536):
            a,c = sizes(b,m,k,cost)
            print(m,a,c,sizes(b,m,k,full)[1])


if __name__=='__main__':
    report()
