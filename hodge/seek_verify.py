"""Validate candidate streams and reconstruct every indexed read."""
import zlib
from seek import WIDTH, build, compress, groups, lookup


def verify(series, lines):
    source = iter(lines)
    tag, built, linked = next(source).split()
    assert tag == 'zlib'
    same = (built, linked) == (zlib.ZLIB_VERSION, zlib.ZLIB_RUNTIME_VERSION)
    different = 0
    output = {}
    for key, entries in sorted(series.items()):
        originals = [x for x, _ in entries]
        for visits in (1, 3, 9):
            packets = []
            for i, block in enumerate(groups(originals, visits)):
                *label, body = next(source).split()
                assert label == [*key, str(visits), str(i)]
                candidate = bytes.fromhex(body)
                assert body == candidate.hex()
                regenerated = compress(block)
                if regenerated != candidate:
                    different += 1
                packets.append(candidate)
            data = build(originals, visits, packets)
            sizes = [min(WIDTH*visits, len(x)) for x in packets]
            pos = len(sizes)*4
            for i, size in enumerate(sizes):
                assert int.from_bytes(data[4*i:4*i+4], 'little') == pos
                expected = packets[i] if size < WIDTH*visits else b''.join(
                    originals[i*visits:(i+1)*visits])
                assert data[pos:pos+size] == expected
                pos += size
            assert pos == len(data)
            reads = []
            for i, original in enumerate(originals):
                unpacked, fetched = lookup(data, visits, i)
                assert unpacked == original and fetched == sizes[i//visits]
                reads.append(fetched)
            assert sum(reads) == visits*sum(sizes)
            output[key, visits] = (len(data), tuple(reads))
    assert next(source, None) is None
    if same and different:
        raise ValueError('same-version recompression mismatch')
    return output, different
