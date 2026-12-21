"""Independent byte counts and decisions from signed digits, without rank coding."""
from math import factorial


def cost(n,k):
    space = factorial(n)//(factorial(k)*factorial(n-k))*pow(14,k)
    size = 0
    while 256**size<space:
        size += 1
    return 1+size


def choices(payload,codec):
    counts = ([220,192] if codec=='Split' else [208,204])+[13,17]
    def digits(field):
        i = 0
        for n in counts:
            j = i+4+(n+1)//2
            data = [value-7 for byte in field[i+4:j] for value in (byte%16,byte//16)]
            yield data[:n]
            i = j
        assert i==len(field)
    # In signed coordinates sums and differences range from -14 to 14,
    # so the only multiple of 15 in this interval is zero.
    for x,y in zip(digits(payload[:238]),digits(payload[238:]),strict=True):
        n = len(x)
        a,b = cost(n,n-x.count(0)),cost(n,n-y.count(0))
        diff = cost(n,sum(i!=j for i,j in zip(x,y,strict=True)))
        plus = cost(n,sum(i!=-j for i,j in zip(x,y,strict=True)))
        yield a+b,a+diff,a+plus,plus+diff


def verify(payload,codec,modes,encoded):
    expected = 32+int(modes!=1)
    ids = []
    for row in choices(payload,codec):
        best = min(row[:modes])
        expected += best
        ids.append(row.index(best))
    if expected>=476:
        assert encoded==payload
    else:
        assert len(encoded)==expected
        if modes!=1:
            assert encoded[0]==sum(v*4**i for i,v in enumerate(ids))
    return ids
