"""Worst-case skip record when the visit index is partially known."""
from marked_visits import cost, extremes


def width(n, k, visits):
    cuts = [0, *sorted(visits), k+1]
    assert all(a < b for a, b in zip(cuts, cuts[1:]))
    return (cost(n, [b-a for a, b in zip(cuts, cuts[1:])])-1).bit_length()


def bounds(n, k, bits):
    groups = 2**bits
    size, residue = divmod(k, groups)
    assert size > 0 and residue == 0
    lower = (extremes(n, k+1, size+1, False)[0]-1).bit_length()
    stride = max(width(n, k, range(i+1, k+1, groups)) for i in range(groups))
    blocks = max(width(n, k, range(i+1, i+size+1)) for i in range(0, k, size))
    best = min(stride, blocks)
    assert lower <= best
    return size, lower, stride, blocks, best-lower, best+bits


if __name__ == '__main__':
    print('bits candidates lower stride contiguous gap with_hint')
    for b in range(7):
        print(b, *bounds(255, 64, b))
