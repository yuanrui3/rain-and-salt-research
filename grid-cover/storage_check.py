"""Auxiliary round-trip for the byte-aligned widths, outside the objective."""
from bisect import bisect_left


def serialize(records,p):
    if p not in (16,24,32,48) or not records:
        raise ValueError('Expected a nonempty supported table')
    m = 2**p-1
    data = bytearray()
    prior = -1
    for i,(end,q) in enumerate(records):
        if not (0<=q<=m and prior<end<=m):
            raise ValueError('Invalid record')
        if i<len(records)-1:
            data.extend(end.to_bytes(p//8,'little'))
        elif end!=m:
            raise ValueError('Missing terminal endpoint')
        prior = end
    for _,q in records:
        data.extend(q.to_bytes(p//8,'little'))
    return bytes(data)


def read(data,p):
    if p not in (16,24,32,48):
        raise ValueError('Unsupported width')
    w = p//8
    if not data or len(data)%w or (len(data)//w)%2==0:
        raise ValueError('Invalid stream length')
    words = [sum(data[i+k]<<(8*k) for k in range(w)) for i in range(0,len(data),w)]
    n = (len(words)+1)//2
    ends = words[:n-1]+[2**p-1]
    if any(a>=b for a,b in zip(ends,ends[1:])):
        raise ValueError('Invalid endpoints')
    return ends,words[n-1:]


def check(records,p):
    data = serialize(records,p)
    assert len(data)*8==(2*len(records)-1)*p
    ends,reps = read(data,p)
    assert len(ends)==len(reps)==len(records)
    first = 0
    for j,(end,q) in enumerate(records):
        # An integer cell is selected by its index, including singleton zero.
        assert ends[j]==end and reps[j]==q
        assert bisect_left(ends,first)==bisect_left(ends,end)==j
        first = end+1
    assert first==2**p
