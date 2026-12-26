"""Independent certificate by compressing the cell constraints and packing them."""
from fractions import Fraction
from bisect import bisect_left


def runs(intervals,m):
    """Stream maximal runs of cells with identical extreme path indices.

    Cells are {0} followed by ((k-1)/m,k/m]. We isolate the first grid
    point weakly above each cut and the first point strictly above it.
    """
    changes = {0:[0,0]}
    for a,b in intervals:
        if not (isinstance(a,Fraction) and isinstance(b,Fraction)):
            raise TypeError("Cut bounds must be exact fractions")
        u,v = a*m,b*m
        ceil_a,ceil_b = -((-u)//1),-((-v)//1)
        floor_a,floor_b = u//1,v//1
        if ceil_a!=ceil_b or floor_a!=floor_b:
            raise ArithmeticError('Unresolved grid comparison')
        # A cut leaves the left limit of cell k when x <= (k-1)/m.
        # Its class has changed at the upper endpoint when x < k/m.
        if ceil_a<m:
            changes.setdefault(ceil_a+1,[0,0])[0] += 1
        changes.setdefault(floor_a+1,[0,0])[1] += 1
    result = []
    l = h = 0
    for start,(dl,dh) in sorted(changes.items()):
        l += dl
        h += dh
        assert 0<=l<=h<=len(intervals) and 0<=start<=m
        result.append((start,l,h))
    assert result[-1][2]==len(intervals)
    return result


def packing(cells,left,right):
    # left[i], right[i] are the full compatible center range for path i.
    # A center is attainable if it occurs at a grid point (cell upper end).
    attainable = sorted({h for start,l,h in cells})
    selected = []
    common_end = -1
    for k,l,h in cells:
        j = bisect_left(attainable,left[h])
        if j==len(attainable) or attainable[j]>right[l]:
            return selected,k
        if attainable[j]>common_end:
            selected.append(k)
            common_end = right[l]
    return selected,None


def verify(records,failure,cells,m,left,right):
    from bisect import bisect_right
    starts = [k for k,l,h in cells]
    def extremes(k):
        return cells[bisect_right(starts,k)-1][1:]
    cursor = 0
    for end,q in records:
        assert cursor<=end<=m and 0<=q<=m
        a,b = extremes(cursor)[0],extremes(end)[1]
        c = extremes(q)[1]
        assert left[b]<=c<=right[a]
        cursor = end+1
    selected,missing = packing(cells,left,right)
    assert missing==failure
    if missing is None:
        assert cursor==m+1 and len(selected)==len(records)
    else:
        assert cursor==missing
