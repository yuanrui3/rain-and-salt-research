"""Use only invented byte arrays. The decoder has no access to a surface."""
import random
from seek import WIDTH, build, choose, compress, groups, inflate, lookup


def reject(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError('accepted invalid input')


def run():
    assert choose(b'ab', b'cd') == b'ab'
    rng = random.Random(702)
    noisy = [bytes(rng.randrange(256) for _ in range(WIDTH)) for _ in range(9)]
    repeated = [bytes([i])*WIDTH for i in range(9)]
    counts = set()
    for records in ([bytes(WIDTH)]*9, repeated, noisy, repeated[:3]+noisy[3:]):
        for visits in (1, 3, 9):
            chunks = groups(records, visits)
            candidates = list(map(compress, chunks))
            data = build(records, visits, candidates)
            sizes = [min(WIDTH*visits, len(c)) for c in candidates]
            assert len(data) == sum(sizes)+4*len(chunks)
            reads = []
            for i, wanted in enumerate(records):
                out, fetched = lookup(data, visits, i)
                assert out == wanted and fetched == sizes[i//visits]
                reads.append(fetched)
                counts.add(fetched < WIDTH*visits)
            assert sum(reads) == visits*sum(sizes)
            reject(lookup, bytes(4)+data[4:], visits, 0)
            if visits < 9:
                reject(lookup, data[:4]+data[:4]+data[8:], visits, 0)
            reject(lookup, data, visits, 9)
            reject(build, records, visits, candidates[:-1])
            reject(inflate, candidates[0][:-1], visits*WIDTH)
            reject(inflate, candidates[0]+b'x', visits*WIDTH)
            reject(inflate, candidates[0], visits*WIDTH-1)
            reject(inflate, candidates[0], visits*WIDTH+1)
    assert counts == {True, False}
    reject(groups, noisy, 2)
    reject(groups, repeated[:-1], 1)
    print('PASS 108 invented lookups, index costs, read weights and invalid streams')


if __name__ == '__main__':
    run()
