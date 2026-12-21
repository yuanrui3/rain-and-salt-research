"""Independent record construction from the hex digits of the original."""
from fractions import Fraction
from functools import lru_cache
from math import comb


@lru_cache(None)
def order_span(n, k, w):
    # Given r occupied sites in one strip, the r+1 empty gaps are
    # exchangeable. Remove the two outside gaps when r is positive.
    total = Fraction(0)
    for r in range(1, min(w, k)+1):
        count = comb(w, r)*comb(n-w, k-r)
        mean = w-2*Fraction(w-r, r+1)
        total += count*mean
    return (n//w)*total/comb(n, k)


def to_bytes(digits):
    if len(digits) % 2:
        digits += '0'
    return bytes.fromhex(''.join(digits[i:i+2][::-1] for i in range(0, len(digits), 2)))


def verify(family, data, records):
    blocks = [(220, 11), (192, 12)] if family == 'Split' else [(208, 13), (204, 12)]
    peaks = b''
    digits = ''
    kept = ''
    headers = []
    expected = Fraction(0)
    for size, width in blocks:
        peaks += data[:4]
        payload, data = data[4:4+size//2], data[4+size//2:]
        block = ''.join(f'{byte:02x}'[::-1] for byte in payload)
        assert len(block) == size and 'f' not in block
        digits += block
        expected += order_span(size, size-block.count('7'), width)
        for j in range(0, size, width):
            row = block[j:j+width]
            core = row.strip('7')
            kept += core
            headers.append(row.index(core)+16*len(row.rstrip('7')) if core else 0)
    assert not data
    mask = ''.join('0' if c == '7' else '1' for c in digits)
    flags = int(mask[::-1], 2).to_bytes(52, 'little')
    active = digits.replace('7', '')
    assert records[1] == bytes([1])+peaks+flags+to_bytes(active)
    assert records[2] == bytes([2])+peaks+bytes(headers)+to_bytes(kept)
    # Complementing a fixed-weight mask reverses its integer ordering.
    cardinality = comb(412, len(active))
    vacant = [i for i, x in enumerate(mask) if x == '0']
    reverse = sum(comb(v, j+1) for j, v in enumerate(vacant))
    rank = cardinality-1-reverse
    count_bytes = 2
    while 2**(8*count_bytes-9) < cardinality:
        count_bytes += 1
    prefix = (512*rank+len(active)).to_bytes(count_bytes, 'little')
    assert records[3] == bytes([3])+peaks+prefix+to_bytes(active)
    assert list(map(len, records)) == [215, 61+(len(active)+1)//2,
                                      9+len(headers)+(len(kept)+1)//2,
                                      9+count_bytes+(len(active)+1)//2]
    return len(active), len(kept), expected
