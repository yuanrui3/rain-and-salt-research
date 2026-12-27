"""Index contrast classes by an input interval and an offset representative."""
from budget import cost,require_int
from recovery_window import Transfer


def intervals(r,b,s):
    d=2*r-b
    if d<=0:
        yield 0,r
    else:
        if s>=d:
            yield 0,s-d
        if s+d<=r:
            yield s+d,r


def blocks(n,b,h):
    # Emit (start, width, first offset, last offset) for runs of labels.
    if b>=n:
        yield 0,0,0,0
    for r in range(min(n,b+1)):
        for s in range(r+1):
            middle=False
            for lo,hi in intervals(r,b,s):
                if h>r-h:
                    yield s,n-r,lo,hi
                    continue
                if lo<h:
                    yield s,n-r,lo,min(hi,h-1)
                if not middle and max(lo,h)<=min(hi,r-h):
                    a=max(lo,h)
                    yield s,n-r,a,a
                    middle=True
                if hi>r-h:
                    yield s,n-r,max(lo,r-h+1),hi


def encode(f,b,h):
    require_int(b,h)
    n,s,l,w=f.cap,f.start,f.low,f.width
    if cost(n,s,l,w)>b:
        raise ValueError('Past exceeds budget')
    if not w:
        return 0
    r=n-w
    if h<=l<=r-h:
        l=min(max(a,h) for a,z in intervals(r,b,s) if max(a,h)<=min(z,r-h))
    base=0
    for start,width,low,high in blocks(n,b,h):
        if start==s and width==w and low<=l<=high:
            return base+l-low
        base+=high-low+1
    raise ArithmeticError('No representative')


def decode(n,b,h,k):
    require_int(n,b,h,k)
    for s,w,lo,hi in blocks(n,b,h):
        if k<=hi-lo:
            return Transfer(n,s,lo+k,w)
        k-=hi-lo+1
    raise ValueError('Unused label')
