"""Cross-check the changed symbol pairs on every segment and their peak errors."""
from bisect import bisect_right
from math import dist
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).resolve().parents[1]/'finite-save'))
from segments import index,stream
from differences import delta
from extrema import actual,TOL


def changed_segments(cuts,steps,rows,records):
    # Membership at both sides proves classification throughout the segment.
    upper = [x for x,_ in records]
    value = index(cuts)
    select = index(upper)
    ref_after = index(cuts,True)
    bin_after = index(upper,True)
    centers = [value(x) for _,x in records]
    for segment,(l,h,i,j) in enumerate(stream(cuts,records)):
        if segment:
            assert (ref_after(l),bin_after(l))==(i,j)
        assert (value(h),select(h))==(i,j)
        yield segment,i,centers[j],delta(steps,i,centers[j])


def reverse_peak(fields,steps,rows,spans):
    # Independent symbol retrieval by binary search, and scalar site distances.
    cache = {}
    peak = 0.
    for ordinal,i,j,expected in reversed(spans):
        times = {k for step in steps[min(i,j):max(i,j)] for k,_,_ in step}
        assert times==expected.keys()
        for k in times:
            def at(z):
                row = rows[k]
                return row[bisect_right(row,z,key=lambda x:x[0])-1][1]
            pair = at(i),at(j)
            assert pair==expected[k] and pair[0]!=pair[1]
            if pair not in cache:
                a,b = pair
                cache[pair] = max(dist(x,y) for x,y in zip(fields[a],fields[b],strict=True))
            peak = max(peak,cache[pair])
    return peak


def checked_peak(fields,steps,rows,spans):
    best = actual(fields,((n,changes) for n,i,j,changes in spans))
    assert abs(reverse_peak(fields,steps,rows,spans)-best[0])<=TOL
    return best
