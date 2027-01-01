"""Conservative evidence inventory. Receives no model features or predictions."""
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from label_join import Capture, join


@dataclass(frozen=True)
class Review:
    glass: tuple
    glare: tuple
    blade: tuple

    def validate(self):
        for pair in (self.glass, self.glare, self.blade):
            if type(pair) is not tuple or len(pair) != 2:
                raise ValueError('both camera judgments required')
            if any(x is not None and (type(x) is not int or x not in (0, 1)) for x in pair):
                raise ValueError('binary judgment or explicit unknown required')


@dataclass(frozen=True)
class Assessment:
    glass: Optional[int]
    glare: tuple
    flags: tuple

    def group(self):
        if self.glass is None or None in self.glare:
            return 'unresolved'
        return (('clean', 'glare'), ('glass', 'both'))[self.glass][max(self.glare)]


def combine(a, b):
    flags = set()
    for item in (a, b):
        if type(item) is not Review:
            raise ValueError('review required')
        item.validate()
    for field in ('glass', 'glare', 'blade'):
        pairs = (getattr(a, field), getattr(b, field))
        if any(None in pair for pair in pairs):
            flags.add(field + '_unknown')
        if any(x is not None and y is not None and x != y for x, y in zip(*pairs)):
            flags.add(field + '_disagreement')
    if 1 in a.blade + b.blade:
        flags.add('blade_overlap')
    if any(set(x.glass) == {0, 1} for x in (a, b)):
        flags.add('glass_mixed_views')
    votes = set(a.glass + b.glass)
    # A different reader AND a different camera can be the only pair
    # with known opposite judgments. The cause of this conflict is unknown.
    if {0, 1} <= votes and not flags.intersection({'glass_disagreement', 'glass_mixed_views'}):
        flags.add('glass_cross_review_views')
    glass = a.glass[0] if len(votes) == 1 and set(a.blade + b.blade) == {0} else None
    glare = tuple(x if x == y else None for x, y in zip(a.glare, b.glare))
    return Assessment(glass, glare, tuple(sorted(flags)))


def inventory(source, keys, first, second):
    # Verify each complete receipt set before constructing dictionaries.
    panels = []
    for rows in (first, second):
        rows = tuple(rows)
        join(source, keys, ((image, None) for image, _ in rows))
        panels.append(dict(rows))
    one, two = panels
    paired = {image: combine(one[image], two[image]) for image in one}
    def lookup(k):
        v = k.image
        if v is None:
            return Assessment(None, (None, None), ('unavailable',))
        return paired[Capture(source, k.segment, v.main, v.wide,
                              v.main_start, v.main_end, v.wide_start, v.wide_end)]
    return tuple((k, lookup(k)) for k in keys)
