"""Independent sliding windows, minimum cover and packing checks."""
from collections import Counter


def right_edges(rows,r):
    active = Counter()
    end = 0
    right = []
    for start in range(len(rows)+1):
        while end<len(rows):
            if len(active)+sum(k not in active for k in rows[end])>r:
                break
            active.update(rows[end])
            end += 1
        right.append(end)
        if start<end:
            for k in rows[start]:
                active[k] -= 1
                if active[k]==0:
                    del active[k]
        else:
            end += 1
    return right


def optimum(rows,r):
    right = right_edges(rows,r)
    reverse = right_edges(rows[::-1],r)
    n = len(rows)
    best = [0]*(n+2)
    for i in range(n,-1,-1):
        first = n-reverse[n-i]
        best[i] = 1+min(best[right[j]+1] for j in range(first,right[i]+1))
    return best[0]


def verify(rows,r,blocks,selected):
    n = len(rows)
    def distance(i,j):
        return len(set().union(*rows[i:j]))
    assert len(blocks)==optimum(rows,r)
    cursor = 0
    for i,j,k in blocks:
        assert i==cursor and i<=j<=k<=n
        assert max(distance(i,j),distance(j,k))<=r
        assert j==n or distance(i,j+1)>r
        assert k==n or distance(j,k+1)>r
        cursor = k+1
    assert cursor==n+1
    assert selected[0]==0 and len(selected)<=len(blocks)
    for a,b in zip(selected,selected[1:]):
        assert a<b<=n and distance(a,b)>2*r>=distance(a,b-1)
    assert distance(selected[-1],n)<=2*r
