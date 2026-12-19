"""Loss decisions under one common, bounded vertical reference error."""

from gaps import bounds, possible, require


def shared(times, visits, offset, resolution):
    """Return all decisions feasible at some single real offset (Offset.md)."""
    require(isinstance(visits, (list, tuple)), 'visits')
    possible(times, 'Q'*len(visits))  # same clock and length checks
    require(offset is not None, 'offset')
    bounds(offset)
    require(type(resolution) is int and resolution >= 0, 'resolution')
    for v in visits:
        bounds(v)
    a, c = offset
    results = set()
    # [a,c] permits every visit STRICTLY AFTER i to be quiet.
    for i in reversed(range(len(visits))):
        v = visits[i]
        if v is None or v[0]+a < -resolution or v[1]+c > resolution:
            if len(times)-i-1 >= 3 and times[-1]-times[i+1] >= 2:
                results.add(('bracket', times[i], times[i+1], times[-1]-times[i+1]))
            else:
                results.add(('censored', times[-1]))
        if v is not None:
            a = max(a, -resolution-v[1])
            c = min(c, resolution-v[0])
            if a > c:
                break
    else:
        results.add(('never',))
    return frozenset(results)
