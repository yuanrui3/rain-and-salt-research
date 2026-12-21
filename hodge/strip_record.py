"""Reversible storage of two four-bit blocks. Input and output are bytes."""
import math
import struct
from fractions import Fraction


GRID = ((16, 13), (17, 12))
LAYOUTS = {'Direct': GRID, 'Cosine': GRID, 'Split': ((20, 11), (16, 12))}
RAW, MASK, STRIP, RANK = range(4)
ZERO = 7


def compress_set(indices, n):
    k = len(indices)
    rank = sum(math.comb(pos, i) for i, pos in enumerate(indices, 1))
    bits = (math.comb(n, k)-1).bit_length()
    return (k+(rank << 9)).to_bytes((9+bits+7)//8, 'little')


def read_set(data, n):
    if len(data) < 2:
        raise ValueError('missing count')
    k = int.from_bytes(data[:2], 'little') & 511
    if k > n:
        raise ValueError('invalid count')
    count = math.comb(n, k)
    size = (9+(count-1).bit_length()+7)//8
    rank = int.from_bytes(data[:size], 'little') >> 9
    if len(data) < size or rank >= count:
        raise ValueError('invalid rank or padding')
    reverse = []
    pos = n
    for i in range(k, 0, -1):
        pos -= 1
        while math.comb(pos, i) > rank:
            pos -= 1
        reverse.append(pos)
        rank -= math.comb(pos, i)
    return reverse[::-1], size


def expected_span(n, k, width):
    if not 0 <= k <= n or not 1 <= width <= n or n % width:
        raise ValueError('invalid block')

    def empty(m):
        return Fraction(math.comb(n-m, k), math.comb(n, k))

    return (n//width)*sum(1-empty(j+1)-empty(width-j)+empty(width)
                           for j in range(width))


def nibbles(data, count):
    if len(data) != (count+1)//2 or (count % 2 and data[-1] >> 4):
        raise ValueError('length or padding')
    return [(data[i//2] >> (4*(i%2))) & 15 for i in range(count)]


def pack(values):
    return bytes(a+16*b for a, b in zip(values[::2], values[1::2]+[0]))


def spans(values, layout):
    start = 0
    for rows, width in layout:
        for _ in range(rows):
            yield values[start:start+width]
            start += width


def parse(data, layout):
    if len(data) != 214:
        raise ValueError('original length')
    peaks = bytearray()
    all_values = []
    offset = 0
    for rows, width in layout:
        count = rows*width
        peak = data[offset:offset+4]
        scale, = struct.unpack('<f', peak)
        end = offset+4+count//2
        values = nibbles(data[offset+4:end], count)
        if (not math.isfinite(scale) or scale < 0 or 15 in values
                or (not scale and any(x != ZERO for x in values))):
            raise ValueError('invalid original')
        peaks.extend(peak)
        all_values.extend(values)
        offset = end
    return bytes(peaks), all_values


def encode(family, data, mode):
    layout = LAYOUTS[family]
    peaks, values = parse(data, layout)
    if mode == RAW:
        return bytes([RAW])+data
    if mode == RANK:
        active = [i for i, v in enumerate(values) if v != ZERO]
        return bytes([RANK])+peaks+compress_set(active, 412)+pack([values[i] for i in active])
    if mode == MASK:
        bits = sum(1 << j for j, v in enumerate(values) if v != ZERO)
        return bytes([MASK])+peaks+bits.to_bytes(52, 'little')+pack(
            [v for v in values if v != ZERO])
    if mode != STRIP:
        raise ValueError('invalid mode')
    header = bytearray()
    keep = []
    for row in spans(values, layout):
        used = [j for j, v in enumerate(row) if v != ZERO]
        if not used:
            header.append(0)
            continue
        start, end = used[0], used[-1]+1
        header.append(start+16*end)
        keep.extend(row[start:end])
    return bytes([STRIP])+peaks+header+pack(keep)


def decode(family, record):
    layout = LAYOUTS[family]
    if len(record) < 9:
        raise ValueError('truncated')
    mode = record[0]
    if mode == RAW:
        parse(record[1:], layout)
        return record[1:]
    if mode == RANK:
        indices, size = read_set(record[9:], 412)
        body = 9+size
    elif mode == MASK:
        bits = int.from_bytes(record[9:61], 'little')
        if len(record) < 61 or bits >> 412:
            raise ValueError('mask length or padding')
        indices = [i for i in range(412) if (bits >> i) & 1]
        body = 61
    elif mode == STRIP:
        body = 9+sum(rows for rows, _ in layout)
        if len(record) < body:
            raise ValueError('strip header')
        indices = []
        offset = 0
        for code, row in zip(record[9:body], spans(range(412), layout)):
            a, b = code & 15, code >> 4
            if code and not a < b <= len(row):
                raise ValueError('strip limits')
            indices.extend(range(offset+a, offset+b))
            offset += len(row)
    else:
        raise ValueError('unknown mode')
    values = [ZERO]*412
    for i, value in zip(indices, nibbles(record[body:], len(indices))):
        values[i] = value
    cut = math.prod(layout[0])
    original = record[1:5]+pack(values[:cut])+record[5:9]+pack(values[cut:])
    if encode(family, original, mode) != record:
        raise ValueError('noncanonical record')
    return original
