"""Independent construction from affine lines and scalar bounds."""
from fractions import Fraction as Q


def clip(rows):
    # Each row bounds slope*x from above.
    lo, hi = Q(0), Q(1)
    for slope, bound in rows:
        if slope > 0:
            hi = min(hi, Q(bound, slope))
        elif slope < 0:
            lo = max(lo, Q(bound, slope))
        elif bound < 0:
            return None
    return (lo,hi) if lo <= hi else None


def lines(functions):
    result = set()
    for u,v in functions:
        for w,z in functions:
            slope, offset = Q(v,z), Q(u-w,z)
            # x <= slope*x+offset <= 1.
            domain = clip([(1-slope,offset),(slope,1-offset)])
            if domain is not None:
                result.add(tuple((x, slope*x+offset) for x in domain))
    return sorted(result)


def eliminate(first, second):
    (a,b),(p,q) = first
    (c,d),(x,y) = second
    lower, upper = [(0,0)], [(0,1)]
    bounds = []
    # Write both containment conditions as m*s <= n*r+k.
    for m,n,k in ((x-c,p-a,a-c),(d-y,b-q,d-b)):
        if m == 0:
            bounds.append((-n,k))
        else:
            (upper if m > 0 else lower).append((Q(n,m),Q(k,m)))
    for m,n in lower:
        for u,v in upper:
            bounds.append((m-u,v-n))
    return clip(bounds)


def contains(segment, pair):
    (c,d),(x,y) = segment
    a,b = pair
    return clip([(x-c,a-c),(d-y,d-b)]) is not None


def is_covered_by(first, second):
    for line in first:
        spans = [eliminate(line,other) for other in second]
        end = Q(1)
        while end:
            new = min([end]+[s[0] for s in spans if s is not None and s[1] >= end])
            if new == end:
                return False
            end = new
    return True
