"""Partial identification of the last resolved visit on a declared schedule."""


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def bounds(value):
    if value is None:
        return
    require(isinstance(value, tuple) and len(value) == 2 and
            all(type(x) is int for x in value) and value[0] <= value[1], 'bounds')


def classify(hit, miss, resolution):
    """Closed level intervals in a common integer unit. None means unavailable."""
    require(type(resolution) is int and resolution >= 0, 'resolution')
    bounds(hit)
    bounds(miss)
    if hit is None or miss is None:
        return '?'
    lo, hi = hit[0]-miss[1], hit[1]-miss[0]
    if lo > resolution or hi < -resolution:
        return 'R'
    if lo >= -resolution and hi <= resolution:
        return 'Q'
    return '?'


def possible(times, states):
    """Return distinct completed-record decisions, without assigning probabilities."""
    require(isinstance(times, (list, tuple)) and times and
            all(type(t) is int for t in times) and times[0] == 0 and
            all(a < b for a, b in zip(times, times[1:])), 'clock')
    require(isinstance(states, str) and len(states) == len(times) and
            all(s in 'RQ?' for s in states), 'states')
    decisions = set()
    # All later visits can be quiet until the first mandatory R in this scan.
    for i in reversed(range(len(states))):
        if states[i] == 'Q':
            continue
        if len(times)-i-1 >= 3 and times[-1]-times[i+1] >= 2:
            decisions.add(('bracket', times[i], times[i+1], times[-1]-times[i+1]))
        else:
            decisions.add(('censored', times[-1]))
        if states[i] == 'R':
            break
    else:
        decisions.add(('never',))
    return frozenset(decisions)
