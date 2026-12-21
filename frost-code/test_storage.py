"""Check the stated storage accounting on a concrete bit stream."""
from partition import decode, first_saving, uniform
from random import Random


def pack(bins, values):
    count = len(bins)
    width = (count-1).bit_length()
    out = bytearray([count])
    lookup = []
    for index, (end, representative) in enumerate(bins):
        out.extend((end, representative))
        assert len(lookup) <= representative <= end
        lookup.extend([index]*(end+1-len(lookup)))
    assert len(lookup) == 218
    pending = size = 0
    for value in values:
        assert 0 <= value < 218
        pending |= lookup[value] << size
        size += width
        if size >= 8:
            out.append(pending & 255)
            size -= 8
            pending >>= 8
    if size:
        out.append(pending)
    return bytes(out)


def unpack(blob, n):
    count = blob[0]
    assert 1 <= count <= 218
    width = (count-1).bit_length()
    header = 1+2*count
    assert len(blob) == header+(width*n+7)//8
    bins = list(zip(blob[1:header:2], blob[2:header:2], strict=True))
    start = 0
    for end, r in bins:
        assert start <= r <= end < 218
        start = end+1
    assert start == 218
    bits = ''.join(format(v, '08b')[::-1] for v in blob[header:])
    assert '1' not in bits[width*n:]
    result = []
    for i in range(n):
        index = int(bits[i*width:(i+1)*width][::-1] or '0', 2)
        assert index < count
        result.append(bins[index][1])
    return result


def verify(bins):
    k = len(bins)
    boundary = first_saving(k)
    values = list(range(218))
    Random(409).shuffle(values)
    lookup = decode(218, bins)
    for n in (0, 1, 7, 8, 9, 218, 219, 4096) + (() if boundary is None else (boundary-1, boundary)):
        source = (values*(n//218+1))[:n]
        blob = pack(bins, source)
        assert unpack(blob, n) == list(lookup[source])
        assert (len(blob) < n) == (boundary is not None and n >= boundary)


def run():
    for k in range(1, 219):
        verify(uniform(218, k))
    # Include nonuniform partitions, and code widths of zero and eight.
    verify([(0, 0), (212, 38), (217, 217)])
    print('PASS concrete storage at all counts including padding and break-even boundaries')


if __name__ == '__main__':
    run()
