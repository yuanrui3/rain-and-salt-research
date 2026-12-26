"""Constructed-grid extension. Require a guarantee for arbitrary subcell offsets."""
from collections import defaultdict


def groups(source,m,s):
    if type(m)!=int or type(s)!=int or not 0<s<=m:
        raise ValueError('Expected a nonempty grid range')
    data = defaultdict(list)
    for cell,key in source:
        if type(cell)!=int or not 0<=cell<m:
            raise ValueError('Cut outside the grid')
        data[key].append(cell)
    return [sorted(row) for row in data.values()]


def paired(source,m,s):
    # None means no guarantee uniform over all placements inside the cells.
    singles = set()
    gaps = []
    for row in groups(source,m,s):
        singles.update(r for r in row if r)
        for left,right in zip(row,row[1:]):
            if right-left<=s:
                return None
            gaps.append((left+1,right-s))
    intervals = gaps+[(r,r) for r in singles]
    chosen = []
    for lo,hi in sorted(intervals,key=lambda p:p[1]):
        if not chosen or chosen[-1]<lo:
            chosen.append(hi)
    return tuple(chosen)


def separate(source,m,s):
    # One family per successive pair. No loop over amplitudes.
    families = []
    for row in groups(source,m,s):
        for i,j in zip(row,row[1:]):
            if i==j:
                return None
            families.append((j-min(s,i),j,j-i))
    chosen = []
    last = 0
    while True:
        best = m
        for low,high,width in families:
            endpoint = max(low,last+width)
            if endpoint<=high and endpoint<best:
                best = endpoint
        if best==m:
            return tuple(chosen)
        chosen.append(best)
        last = best


def stream(source,m,s):
    """Run the separate-condition sweep, yielding each new boundary once.

    Raises on an inseparable baseline. All adjacent gaps are checked before
    yielding the first point, so a prefix never masks such an obstruction.
    """
    from heapq import heapify,heappop,heappush
    pending = []
    for row in groups(source,m,s):
        for i,j in zip(row,row[1:]):
            if i==j:
                raise ValueError('Two unshifted changes occupy a cell')
            pending.append((max(0,i-s),j-i,i))
    pending.sort()
    # Each family starts with a constant candidate and then a unit-slope one.
    constants = [(switch+width,switch) for switch,width,i in pending]
    heapify(constants)
    slopes = []
    last = pos = 0
    while True:
        while pos<len(pending) and pending[pos][0]<=last:
            _,width,stop = pending[pos]
            heappush(slopes,(width,stop))
            pos += 1
        while constants and constants[0][1]<=last:
            heappop(constants)
        while slopes and slopes[0][1]<last:
            heappop(slopes)
        if not constants and not slopes:
            return
        nxt = min(constants[0][0] if constants else m,
                  last+slopes[0][0] if slopes else m)
        assert last<nxt<m
        yield nxt
        last = nxt
