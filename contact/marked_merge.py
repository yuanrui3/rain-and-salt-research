"""Concatenate ordinary ramps and at most one marked rank."""
from marked_codec import decode,endpoint,start


def apply(r,x):
    a,w,c = r
    return c+max(0,min(x-a,w))


def combine(left,right):
    a,w,c = left
    b,h,d = right
    low,high = max(c,b),min(c+w,b+h)
    if low>=high:
        return 0,0,apply(right,c)
    return a+low-c,high-low,d+low-b


def merge(n,left,right):
    first,second = type(left)==int,type(right)==int
    if first and second:
        raise ValueError('two markers')
    if not first and not second:
        return combine(left,right),0
    rec = decode(n,left if first else right)
    a,w,c = combine(rec[:3],right) if first else combine(left,rec[:3])
    probes = 0

    def affected(x):
        nonlocal probes
        probes += 1
        u,v = endpoint(n,rec,x if first else apply(left,x))
        return apply(right,u)!=apply(right,v) if first else u!=v

    if not w:
        if not affected(n):
            return c,probes
        lo,hi = -1,n
        while hi-lo>1:
            mid = (lo+hi)//2
            if affected(mid):
                hi = mid
            else:
                lo = mid
        return n+1+c*(n+1)+hi,probes
    d = n-w
    i = 2*a-int(a>0 and not affected(0))
    j = 2*c+int(affected(n))
    pos = i*(2*d+1)+j
    return start(n,d)+pos-int(d==1 and pos>4),probes
