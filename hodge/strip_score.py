"""Score the frozen reversible formats on the original two-block encoders."""
import strip_record as sr
from strip_audit import verify


def measure(family, raw):
    records = [sr.encode(family, raw, m) for m in range(4)]
    for packet in records:
        assert sr.decode(family, packet) == raw
    assert records[0] == bytes([0])+raw
    k, span, expected = verify(family, raw, records)
    layout = sr.LAYOUTS[family]
    _, values = sr.parse(raw, layout)
    mean = 0
    start = 0
    for rows, width in layout:
        n = rows*width
        occupied = sum(v != sr.ZERO for v in values[start:start+n])
        mean += sr.expected_span(n, occupied, width)
        start += n
    assert mean == expected
    lengths = list(map(len, records))
    best = lengths.index(min(lengths))
    advantage = span < expected and lengths[2] < min(lengths[1], lengths[3])
    return (k, span, f'{float(expected):.6f}', *lengths,
            ('Raw', 'Mask', 'Strip', 'Rank')[best], lengths[best], lengths[best]+4,
            'yes' if advantage else 'no')


def main():
    from trace import inputs, slopes, assign, ec
    print('time material assignment family change K span permuted raw mask strip rank mode bytes indexed advantage first_K')
    count = 0
    for time, material, normals in inputs():
        delta = slopes(normals[1])-slopes(normals[0])
        for incoming in (False, True):
            e = assign(delta, incoming)
            for family in ('Direct', 'Cosine', 'Split'):
                raw = ec.encode(family, e)
                stop = 114 if family == 'Split' else 108
                first_k = sum(c != '7' for c in raw[4:stop].hex())
                print(time, material, 'in' if incoming else 'out', family,
                      'nonzero' if e.any() else 'zero', *measure(family, raw), first_k)
                count += 1
    assert count == 162


if __name__ == '__main__':
    main()
