"""A reference observer that never supplies an input to the search."""
from bisect import bisect_left
from collections import Counter
from fractions import Fraction as Q


class Unresolved(ArithmeticError):
    pass


def reference(row,brackets,heat):
    # Each row records initial value at 0 and later values by 1-based cut.
    j = bisect_left(row,heat,lo=1,key=lambda item:brackets[item[0]-1][1])
    if j<len(row):
        a,b = brackets[row[j][0]-1]
        if a<=heat<=b:
            raise Unresolved((heat,a,b))
    return row[j-1][1]


def prefixes(codes,bits):
    """Compute every expected query node from the transmitted counts."""
    s = 2**bits-1
    expected = {}
    for shift in range(bits,0,-1):
        groups = Counter(c>>shift for c in codes.values())
        for prefix,n in groups.items():
            center = (prefix<<shift)+(1<<(shift-1))
            offset = Q(2*center-1,2*s)
            assert offset not in expected and 0<offset<1
            expected[offset] = n
    return expected


def check_trace(left,right,bits,trace,rows,brackets,codes,loads,expected):
    # Only inspect after replay. Compare exact coordinate sets as well as
    # node counts. A stale or misrouted query can leave the counts intact.
    assert len(trace)>=2
    assert [(x,k) for x,k,v in trace[:2]]==[(left,None),(right,None)]
    assert all(keys is not None for _,keys,_ in trace[2:])
    assert codes==expected
    endpoint_keys = {k for k,(u,v) in enumerate(zip(trace[0][2],trace[1][2],strict=True)) if u!=v}
    assert endpoint_keys==set(expected)
    assert sum(loads.values())==bits*len(endpoint_keys)
    assert {((x-left)/(right-left)):n for x,n in loads.items()}==prefixes(expected,bits)
    assert list(loads)==[x for x,k,v in trace[2:]]
    for x,keys,values in trace:
        if keys is None:
            indices = range(len(rows))
        else:
            assert x in loads and loads[x]==len(keys)>0
            pos = (x-left)/(right-left)*(2**bits-1)+Q(1,2)
            assert pos.denominator==1
            center = int(pos)
            half = center & -center
            indices = tuple(sorted(k for k,c in expected.items() if center-half<=c<center+half))
            assert keys==indices
        for k,v in zip(indices,values,strict=True):
            assert v==reference(rows[k],brackets,x)
