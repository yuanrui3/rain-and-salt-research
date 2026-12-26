"""Recover both endpoint symbols from coordinate histories using exact heat."""
from bisect import bisect_left,bisect_right
from endpoint_bytes import save,restore


def check_branch(points,cuts,steps,rows):
    # A row contains the initial symbol at path index zero, then replacements
    # indexed by the number of branch cuts already passed.
    def at(k,x):
        row = rows[k]
        j = bisect_left(row,x,lo=1,key=lambda t:cuts[t[0]-1][0])
        assert j==bisect_left(row,x,lo=1,key=lambda t:cuts[t[0]-1][1])
        return row[j-1][1]

    assert all(row[0][0]==0 for row in rows)
    assert all(0<=a[0]<b[0]<=len(cuts) for row in rows for a,b in zip(row,row[1:]))
    assert sum(len(row)-1 for row in rows)==sum(map(len,steps))
    counts = [0]*(len(points)+1)
    for i,((lo,hi),step) in enumerate(zip(cuts,steps,strict=True)):
        record = save(points,lo)
        left,right = restore(points,record)
        assert left<lo<=hi<right
        counts[int.from_bytes(record,'little')] += len(step)
        assert len(step)==len({k for k,a,b in step})>0
        for k,a,b in step:
            assert 0<=k<len(rows)
            row = rows[k]
            j = bisect_right(row,i,key=lambda t:t[0])
            assert row[j-1][1]==a and row[j]==(i+1,b) and a!=b
            assert (at(k,left),at(k,right))==(a,b)
    return max(counts)
