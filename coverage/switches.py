"""Classify all four-cell coverage choices, allowing nonmonotone outcomes."""
from itertools import product
from math import isfinite

CELLS = ('early wet-first', 'early dry-first', 'late wet-first', 'late dry-first')
CHOICES = tuple(frozenset(i for i, on in enumerate(bits) if on)
                for bits in product((False, True), repeat=4))


def summarize(margins):
    if set(margins) != set(CHOICES) or not all(map(isfinite, margins.values())):
        raise ValueError('Supply one finite margin per subset')
    wins = [s for s in CHOICES if margins[s] < -1e-9]
    ties = sum(abs(x) <= 1e-9 for x in margins.values())
    minimal = [s for s in wins if not any(t < s for t in wins)]
    required = frozenset.intersection(*wins) if wins else None
    lost = [(s, i) for s in wins for i in range(4)
            if i not in s and s | {i} not in wins]
    return (len(wins), ties, 16-len(wins)-ties), minimal, required, lost
