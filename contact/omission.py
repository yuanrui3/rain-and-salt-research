"""Compare kernels before and after a known omission."""
from itertools import combinations
from pathlib import Path
from identity import S, SHIFTS, make, read, words


def compare(keys):
    pairs = {pair for pair in combinations(SHIFTS, 2) if keys[pair[0]+16] == keys[pair[1]+16]}
    return len(set(keys)), pairs


def study(root):
    for mode in ('labels', 'tracks', 'snapshots'):
        first = None
        for seed in range(100, 104):
            rows, _ = make(root, seed)
            stats = []
            for lo in range(-2, 1):
                data = words(rows, 2, lo)
                count, pairs = compare([read(z, None, mode) for z in data])
                for lost in S:
                    n, new = compare([read(z, lost, mode) for z in data])
                    split = bool(pairs-new)
                    mixed = split and bool(new-pairs)
                    if mode == 'labels':
                        assert not split
                    if n > count and first is None:
                        first = seed, lo, lost, count, n, min(pairs-new)
                    stats.append((split, mixed, n > count, n < count, n == count))
            yield mode, seed, tuple(map(sum, zip(*stats)))
        yield mode, first


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for row in study(Path(__file__).resolve().parents[1]):
        print(*row)
