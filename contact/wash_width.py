"""Fixed cap 255. Enumerate canonical staircases, including unreachable ones."""
from bisect import bisect_right
from wash_transfer import Steps

N = 255
blocks = [(1, 0), (1, 1)]
for p in (1, 2, 4, 8, 16, 32, 64, 128):
    blocks.extend((p, w) for w in range(2, 2 + (N - 1) // p))
starts = {}
size = 0
for p, w in blocks:
    starts[p, w] = size
    size += (N - w + 1) * (N - (w - 1) * p if w else 1)
offsets = tuple(starts.values())


def pack(f):
    if f.cap != N:
        raise ValueError('Expected byte cap')
    rank = starts[f.stride, f.jumps] + f.low
    if f.jumps:
        rank += (f.first - 1) * (N - f.jumps + 1)
    return rank.to_bytes(3, 'big')


def unpack(data):
    if type(data) is not bytes or len(data) != 3:
        raise ValueError('Expected three bytes')
    rank = int.from_bytes(data, 'big')
    if rank >= size:
        raise ValueError('Reserved code')
    i = bisect_right(offsets, rank) - 1
    p, w = blocks[i]
    t, low = divmod(rank - offsets[i], N - w + 1)
    return Steps(N, low, w, t + 1 if w else 0, p)
