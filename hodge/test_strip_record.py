"""Check framing and counting on invented coefficient streams only."""
from fractions import Fraction
from itertools import combinations
import math
import random
import struct
import strip_record as sr
from strip_audit import order_span, verify


def fail(call, *args):
    try:
        call(*args)
    except ValueError:
        return
    raise AssertionError('invalid stream accepted')


def tiny():
    checks = 0
    for width in range(1, 7):
        n = 2*width
        for k in range(n+1):
            total = 0
            for rank, occupied in enumerate(sorted(combinations(range(n), k),
                                                   key=lambda a: sum(1 << j for j in a))):
                header = sr.compress_set(occupied, n)
                assert int.from_bytes(header, 'little') == k+512*rank
                assert sr.read_set(header, n) == (list(occupied), len(header))
                for row in (0, 1):
                    hit = [i for i in occupied if i//width == row]
                    total += max(hit)-min(hit)+1 if hit else 0
                checks += 1
            assert sr.expected_span(n, k, width) == Fraction(total, math.comb(n, k))
            assert order_span(n, k, width) == Fraction(total, math.comb(n, k))
    assert checks == 5460


def original(values, split):
    def block(v, scale):
        integer = sum(x << (4*i) for i, x in enumerate(v))
        return struct.pack('<f', scale)+integer.to_bytes(len(v)//2, 'little')
    return block(values[:split], 1.5)+block(values[split:], 0.25)


def cutoffs():
    for rows, first in ((33, 66), (36, 76)):
        for k in range(413):
            header = sr.compress_set(range(k), 412)
            assert (len(header) > rows) == (first <= k <= 412-first)
            assert (math.comb(412, k) > 2**(8*rows-9)) == (len(header) > rows)


def streams():
    rng = random.Random(98)
    empty = [7]*412
    for family, cut in [('Direct', 208), ('Cosine', 208), ('Split', 220)]:
        cases = [empty, [0]*412, [14]*412, [i % 15 for i in range(412)]]
        for i in (0, 1, 10, 11, 12, 13, cut-1, cut, cut+1, 410, 411):
            one = empty.copy()
            one[i] = 0
            cases.append(one)
        for k in range(0, 413, 7):
            values = empty.copy()
            for j in rng.sample(range(412), k):
                values[j] = rng.choice([0, 1, 6, 8, 10, 14])
            cases.append(values)
        for values in cases:
            raw = original(values, cut)
            widths = [11]*20+[12]*16 if cut == 220 else [13]*16+[12]*17
            offset = length = 0
            for w in widths:
                row = bytes(values[offset:offset+w])
                length += len(row.strip(bytes([7])))
                offset += w
            sizes = (215, 61+(413-values.count(7))//2, 9+len(widths)+(length+1)//2)
            records = [sr.encode(family, raw, j) for j in range(4)]
            sizes += (len(records[3]),)
            occupied, span, expected = verify(family, raw, records)
            assert occupied == 412-values.count(7) and span == length
            assert expected == (sr.expected_span(cut, cut-values[:cut].count(7), widths[0])
                                +sr.expected_span(412-cut, 412-cut-values[cut:].count(7), 12))
            for mode, size in enumerate(sizes):
                record = sr.encode(family, raw, mode)
                assert len(record) == size
                assert sr.decode(family, record) == raw
                fail(sr.decode, family, record[:-1])
                fail(sr.decode, family, record+b'x')
        for mode in range(4):
            # Signed zero scales must survive bit for bit.
            raw = original(empty, cut)
            raw = struct.pack('<f', -0.0)+raw[4:]
            assert sr.decode(family, sr.encode(family, raw, mode)) == raw
            for peak in (float('inf'), float('nan'), -1, 0):
                fail(sr.encode, family, struct.pack('<f', peak)+original([0]*412, cut)[4:], mode)
            fail(sr.encode, family, original([15]*412, cut), mode)


def malformed():
    data = original([0]+[7]*411, 208)
    mask = sr.encode('Direct', data, sr.MASK)
    strip = sr.encode('Direct', data, sr.STRIP)
    assert mask[9] == 1 and strip[9] == 16 and mask[-1] == strip[-1] == 0
    for packet, index, code in [(mask, 60, 16), (strip, 9, 17), (strip, 9, 224),
                                (strip, 9, 48), (strip, 0, 4)]:
        fail(sr.decode, 'Direct', packet[:index]+bytes([code])+packet[index+1:])
    # A high zero pad can also be a real coefficient. A two-position
    # span with body 0x00 is a different valid record, not corruption
    # detectable from length alone. A trailing code 7 is redundant.
    pair = strip[:9]+bytes([32])+strip[10:]
    assert sr.decode('Direct', pair) == original([0, 0]+[7]*410, 208)
    fail(sr.decode, 'Direct', pair[:-1]+bytes([112]))
    for packet in (strip, mask):
        for code in (7, 15, 16):
            fail(sr.decode, 'Direct', packet[:-1]+bytes([code]))
    for word in [413, 512, 1+512*412]:
        fail(sr.read_set, word.to_bytes(3, 'little'), 412)


if __name__ == '__main__':
    tiny()
    cutoffs()
    streams()
    malformed()
    print('PASS 5460 support patterns, exact records and malformed inputs')
