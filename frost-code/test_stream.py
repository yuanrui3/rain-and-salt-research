"""Fixed seven-bit implicit mapping. No model or input data required."""


def encode(values):
    acc = size = 0
    out = bytearray()
    for value in values:
        if not isinstance(value, int) or not 0 <= value <= 217:
            raise ValueError('invalid frost index')
        acc |= (value >> 1) << size
        size += 7
        if size >= 8:
            out.append(acc & 255)
            acc >>= 8
            size -= 8
    if size:
        out.append(acc)
    return bytes(out)


def decode(blob, n):
    if n < 0 or len(blob) != (7*n+7)//8:
        raise ValueError('length mismatch')
    packed = int.from_bytes(blob, 'little')
    if packed >> (7*n):
        raise ValueError('nonzero trailing padding')
    labels = [packed >> (7*j) & 127 for j in range(n)]
    if any(label > 108 for label in labels):
        raise ValueError('unused label')
    return [2*label for label in labels]


def test():
    for value in range(218):
        for offset in range(8):
            values = [217]*offset+[value]+[0, 2, 1]
            expected = [i-i%2 for i in values]
            buf = encode(values)
            assert len(buf) == (7*len(values)+7)//8
            assert decode(buf, len(values)) == expected
    for n in range(257):
        values = [i%218 for i in range(n)]
        blob = encode(values)
        assert n-len(blob) == n//8
        assert decode(blob, n) == [i-i%2 for i in values]
    for blob, n in [(b'', 1), (b'\x80', 1), (b'\x00', 0), (b'\x6d', 1), (b'\x7f', 1)]:
        try:
            decode(blob, n)
        except ValueError:
            continue
        raise AssertionError('accepted malformed stream')
    print('PASS 218 inputs at eight offsets, 257 lengths, padding and unused labels')


if __name__ == '__main__':
    test()
