"""Verify snapshot conversion using independent binary counts."""
from itertools import combinations, product
from pathlib import Path
import numpy as np
from test_transfer_panel import independent
from tagged import observe, recover, add, cost, example


def check_cost(a, b):
    # Give each new target within a source class the next free number.
    decoder, code = {}, {}
    for i in sorted(a):
        k = 0
        while (a[i], k) in decoder and decoder[a[i], k] != b[i]:
            k += 1
        decoder[a[i], k] = b[i]
        code[i] = k
    assert all(decoder[a[i], code[i]] == b[i] for i in a)
    width = 0
    while 2**width <= max(code.values()):
        width += 1
    n = 1+max(code.values())
    pairs = [(i,j) for i,j in combinations(sorted(a),2)
             if a[i] == a[j] and code[i] != code[j] and (a[i], n-1) in decoder]
    want = n, width, min(pairs, default=None)
    assert cost(a, b) == want
    return want


def small():
    for size in (1, 2, 3):
        full, reduced = {}, {}
        for i, cells in enumerate(product((0, 1), repeat=2*size)):
            matrix = (cells[:size], cells[size:])
            a, b, t = observe(matrix)
            assert recover(a, b) == t and add(b, t) == a
            full[i] = tuple(map(sum, a))
            reduced[i] = tuple(map(sum, b))
            assert tuple(x-y for x, y in zip(full[i], reduced[i])) == t
        assert check_cost(full, reduced)[0] == (1 if size == 1 else 4)
        assert check_cost(reduced, full)[0] == 4
    for a, b in [(((1,1),), ((0,),)), (((0,1),), ((),)), (((1,),), ((1,),))]:
        try:
            recover(a, b)
        except ValueError:
            continue
        raise AssertionError((a,b))


def validate(root):
    small()
    full, reduced, tagged = example(root)
    table = np.floor(independent(root, 100)*255+.5).astype(int)
    a, b, tag = {}, {}, {}
    from collections import Counter
    from identity import words, read, make
    rows, _ = make(root, 100)
    tracks = {i: read(z, None, 'tracks') for i, z in enumerate(words(rows, 2, -2), -16)}
    bags = {}
    for d in range(-16,17):
        rows = table[[0,1,4,7,11,13], 125+d:129+d]
        readings = (rows[:,1:]-rows[:,:-1])[:,::-1]
        bags[d] = Counter(map(tuple, readings))
        assert np.isin(readings, [0,1]).all()
        a[d] = tuple(readings.sum(axis=0))
        b[d] = tuple(readings[:-1].sum(axis=0))
        tag[d] = tuple(readings[-1])
        assert tuple(map(sum, full[d])) == a[d] and tuple(map(sum, reduced[d])) == b[d]
        assert tagged[d] == (reduced[d], tag[d])
    mismatches = []
    for i, j in combinations(a, 2):
        same = tracks[i] == tracks[j]
        assert same == (bags[i] == bags[j])
        if same != (tagged[i] == tagged[j]):
            mismatches.append((i,j,same))
        assert (a[i] == a[j] and b[i] == b[j]) == (tagged[i] == tagged[j])
    assert mismatches == [(-15,-4,False), (-14,-3,False), (-3,6,True), (1,10,True)]
    assert [len(set(x)) for x in (a.values(), b.values(), zip(a.values(), b.values()),
                                   tagged.values())] == [23,25,31,31]
    assert check_cost(a,b) == (2,1,(-16,4))
    assert check_cost(b,a) == (3,2,(-13,-1))
    print('PASS 528 shift pairs and 84 binary matrices')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    validate(Path(__file__).resolve().parents[1])
