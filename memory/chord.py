"""A finite characterization of representable signed chord midpoints."""
from collections import Counter
from itertools import product


LABELS = ('identical', 'both_static', 'reversed', 'unattainable')


def label(a,b,c,d):
    if a==c and b==d:
        return LABELS[0]
    if a==b and c==d:
        return LABELS[1]
    if a==d and b==c:
        return LABELS[2]
    return LABELS[3]


def direct(a,b,c,d):
    # A new endpoint with nonzero coefficient cannot be cancelled by
    # any other atom. A single extra symbol covers all new zero chords.
    values = [a,b,c,d,object()]
    for u,v in product(values, repeat=2):
        if Counter([b,d,u,u])==Counter([a,c,v,v]):
            return True
    return False


def classify(quadruples):
    counts = Counter()
    for row in quadruples:
        key = label(*row)
        assert direct(*row) == (key != LABELS[3])
        counts[key] += 1
    return tuple(counts[k] for k in LABELS)
