"""Compare observation rules on one known six-site panel."""
from itertools import combinations
from pathlib import Path
from transfer_panel import make, S

WINDOWS = [(span, lo) for span in range(17) for lo in range(-span, 1)
           if span + min(-lo, span+lo) <= 16]
SHIFTS = range(-16, 17)


def words(rows, span, lo):
    return [tuple(tuple(rows[j][128+d+t]-rows[j][127+d+t]
                        for t in range(lo, lo+span+1)) for j in S)
            for d in SHIFTS]


def read(series, lost, mode):
    tracks = tuple(x for j, x in zip(S, series, strict=True) if j != lost)
    if mode == 'labels':
        return tracks
    if mode == 'tracks':
        return tuple(sorted(tracks))
    assert mode == 'snapshots'
    return tuple(tuple(sorted(values)) for values in zip(*tracks))


def summarize(counts):
    worst = [min(n for (width, _, _), n in counts.items() if width == w)
             for w in range(17)]
    assert worst == sorted(worst)
    return worst[2], next((w for w, n in enumerate(worst) if n == 33), None)


def counts(bank, missing, mode):
    return {(span, lo, drop): len({read(z, drop, mode) for z in data})
            for (span, lo), data in bank.items() for drop in (S if missing else (None,))}


def examples(bank, fine, coarse):
    for lo in (-2, -1, 0):
        data = bank[2, lo]
        visits = {-2: (0, -1, -2), -1: (0, -1, 0, 1), 0: (0, 1, 2)}[lo]
        for a, b in combinations(SHIFTS, 2):
            x, y = data[a+16], data[b+16]
            if read(x, None, coarse) == read(y, None, coarse) and read(x, None, fine) != read(y, None, fine):
                return a, b, [(t, *[tuple(site[t-lo] for site in z) for z in (x, y)]) for t in visits]


def study(root):
    assert S == (0, 1, 4, 7, 11, 13)
    banks = {}
    for seed, expected in enumerate(((33, 2), (23, 8), (27, 5), (25, 7)), 100):
        rows, _ = make(root, seed)
        bank = {k: words(rows, *k) for k in WINDOWS}
        assert summarize(counts(bank, True, 'labels')) == expected
        banks[seed] = bank
    print('Labeled controls passed')
    for seed, bank in banks.items():
        for missing in (False, True):
            print(seed, 'five' if missing else 'six',
                  *(summarize(counts(bank, missing, mode))
                    for mode in ('labels', 'tracks', 'snapshots')))
    for fine, coarse in [('labels', 'tracks'), ('tracks', 'snapshots')]:
        print(fine, coarse, examples(banks[100], fine, coarse))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    study(Path(__file__).resolve().parents[1])
