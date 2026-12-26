"""Artificial reversal families. No coverage replay."""
from math import nextafter, inf
from switches import CHOICES, summarize


def test():
    assert len(set(CHOICES)) == len(CHOICES) == 16
    a = frozenset([0])
    b = frozenset([1, 2])
    margins = {s: -1 if a <= s or b <= s else 1 for s in CHOICES}
    counts, minimal, required, lost = summarize(margins)
    assert counts == (10,0,6) and set(minimal) == {a,b}
    assert required == frozenset() and not lost
    # No immediate predecessor of {0,1,2} reverses, but {0} does.
    margins = {s: -1 if s in (a, a | b) else 1 for s in CHOICES}
    margins[a | {1}] = -1e-9
    margins[a | {2}] = 1e-9
    counts, minimal, required, lost = summarize(margins)
    assert counts == (2,2,12) and minimal == [a] and required == a
    assert lost == [(a,1),(a,2),(a,3),(a | b,3)]
    margins = dict.fromkeys(CHOICES, nextafter(1e-9, inf))
    assert summarize(margins) == ((0,0,16), [], None, [])
    margins[frozenset()] = nextafter(-1e-9, -inf)
    assert summarize(margins)[1] == [frozenset()]
    for invalid in [dict(list(margins.items())[1:]), {**margins, a: float('nan')}]:
        try:
            summarize(invalid)
        except ValueError:
            continue
        raise AssertionError('Invalid grid accepted')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
