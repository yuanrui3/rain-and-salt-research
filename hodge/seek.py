"""Archived groups of fixed-width records with an explicit offset index."""
import struct
import zlib


WIDTH = 214


def compress(data):
    writer = zlib.compressobj(9, zlib.DEFLATED, -15, 8, zlib.Z_DEFAULT_STRATEGY)
    return writer.compress(data)+writer.flush(zlib.Z_FINISH)


def inflate(data, size):
    reader = zlib.decompressobj(-15)
    try:
        out = reader.decompress(data, size+1)
    except zlib.error as exc:
        raise ValueError('malformed stream') from exc
    if (len(out) != size or not reader.eof or reader.unused_data
            or reader.unconsumed_tail):
        raise ValueError('stream boundary')
    return out


def choose(original, compressed):
    return compressed if len(compressed) < len(original) else original


def groups(records, visits):
    if visits not in (1, 3, 9) or len(records) != 9 or any(len(x) != WIDTH for x in records):
        raise ValueError('expected nine records in fixed groups')
    return [b''.join(records[i:i+visits]) for i in range(0, 9, visits)]


def build(records, visits, candidates):
    chunks = groups(records, visits)
    if len(chunks) != len(candidates):
        raise ValueError('missing or extra candidate')
    index = bytearray()
    body = bytearray()
    for chunk, candidate in zip(chunks, candidates):
        if inflate(candidate, len(chunk)) != chunk:
            raise ValueError('wrong original')
        index.extend(struct.pack('<I', 4*len(chunks)+len(body)))
        body.extend(choose(chunk, candidate))
    return bytes(index+body)


def lookup(data, visits, ordinal):
    if visits not in (1, 3, 9) or not 0 <= ordinal < 9:
        raise ValueError('invalid lookup')
    n = 9//visits
    if len(data) < 4*n:
        raise ValueError('truncated index')
    offsets = struct.unpack_from('<'+'I'*n, data)+(len(data),)
    size = WIDTH*visits
    if offsets[0] != 4*n or any(not 0 < b-a <= size for a, b in zip(offsets, offsets[1:])):
        raise ValueError('invalid offsets')
    block, slot = divmod(ordinal, visits)
    payload = data[offsets[block]:offsets[block+1]]
    decoded = payload if len(payload) == size else inflate(payload, size)
    return decoded[slot*WIDTH:(slot+1)*WIDTH], len(payload)
