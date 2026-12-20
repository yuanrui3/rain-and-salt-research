"""Independent small subset oracle for a missing reference trace budget."""
from fractions import Fraction as F
from itertools import combinations, product


def best(gains):
    """All at-most-k gains, using descending weights, then input order."""
    ids = sorted(range(len(gains)), key=lambda i: (-gains[i], i))
    totals = [0]
    for i in ids:
        totals.append(totals[-1]+max(gains[i],0))
    return ids, totals


def check():
    subsets = [[] for _ in range(6)]
    for k in range(6):
        subsets[k] = list(combinations(range(5),k))
    count = 0
    for gains in product((0,1,2,4), repeat=5):
        ids, prefix = best(gains)
        for k, choices in enumerate(subsets):
            largest = max(sum(gains[i] for i in s) for s in choices)
            witness = min(s for s in choices if sum(gains[i] for i in s) == largest)
            assert prefix[k] == largest
            assert tuple(sorted(ids[:k])) == witness
            count += len(choices)
    # Four cells, one repeated frost value in slots 1 and 3.
    # Known s2 and s4 agree. Unknown roughness is in [0,1].
    # Loss difference for predicted interactions 1/2 and 0.
    p = F(1,2)
    def difference(left, right):
        r = right-left
        return (p-r)**2-r**2
    independent = [difference(x,y) for x,y in product((0,1),repeat=2)]
    repeated = [difference(x,x) for x in (0,1)]
    assert (min(independent),max(independent)) == (F(-3,4),F(5,4))
    assert set(repeated) == {F(1,4)}
    print('PASS', count, 'trace subsets with ties and shared scalar reference')


if __name__ == '__main__':
    check()
