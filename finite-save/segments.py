"""Merge two lists of right-closed endpoints and check with binary search."""
from bisect import bisect_left,bisect_right
from layout import active,order,ZERO,ONE


def stream(cuts,records):
    indices = active(records)
    yield ZERO,ZERO,0,0
    left = ZERO
    i = j = 0
    while order(left,ONE)<0:
        a = cuts[i] if i<len(cuts) else ONE
        b = records[indices[j]][0]
        cmp = order(a,b)
        right = a if cmp<=0 else b
        if order(left,right)<0:
            yield left,right,i,indices[j]
        if cmp<=0:
            i += 1
        if cmp>=0:
            j += 1
        left = right
    assert i==len(cuts)+1 and j==len(indices)


def index(edges,after=False):
    """An independent right-closed classifier on certified intervals."""
    lower = [a for a,b in edges]
    upper = [b for a,b in edges]
    if any(a>b for a,b in edges) or any(order(a,b)>0 for a,b in zip(edges,edges[1:])):
        raise ValueError('Bad boundary list')
    def locate(x):
        if after:
            first = bisect_right(upper,x[0])
            last = bisect_right(lower,x[1])
            if first!=last and not (first+1==last and edges[first] is x):
                raise ArithmeticError('Ambiguous right limit')
            return last
        first = bisect_left(upper,x[0])
        last = bisect_left(lower,x[1])
        if first!=last and not (first<len(edges) and edges[first] is x):
            raise ArithmeticError('Ambiguous class membership')
        return first
    return locate


def check(cuts,records):
    reference = index(cuts)
    edges = [e for e,h in records]
    encode = index(edges)
    ref_after = index(cuts,True)
    save_after = index(edges,True)
    previous = ZERO
    used = set()
    for left,right,i,j in stream(cuts,records):
        assert order(previous,left)==0
        if left!=right:
            assert ref_after(left)==i and save_after(left)==j
            x = (left[1]+right[0])/2
            assert left[1]<x<right[0]
            assert reference((x,x))==i and encode((x,x))==j
        assert reference(right)==i and encode(right)==j
        previous = right
        used.add(j)
    assert previous==ONE and sorted(used)==active(records)
