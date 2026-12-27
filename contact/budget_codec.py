"""Fixed-width labels for a known cap and tick budget, with adjacent merges."""
from math import isqrt
from recovery_window import Transfer
from budget import cost,require_int


def encode(f,b):
    n,s,l,w=f.cap,f.start,f.low,f.width
    require_int(b)
    if cost(n,s,l,w)>b:
        raise ValueError('Transfer exceeds budget')
    if not w:
        return min(2*l,2*(n-l)+1)
    r=n-w
    block=sum(
        (j+1)**2 if 2*j<=b else (b-j+1)*(b-j+2) for j in range(r))
    base=min(n+1,2*max(0,b-n+1))+block
    if 2*r<=b:
        return base+s*(r+1)+l
    j=r-abs(s-l)
    return base+j*(j+1)+2*min(s,l)+int(s>l)


def decode(n,b,k):
    require_int(n,b,k)
    c=min(n+1,2*max(0,b-n+1))
    if k<c:
        return Transfer(n,0,n-k//2 if k%2 else k//2,0)
    k-=c
    for r in range(min(n,b+1)):
        size=(r+1)**2 if 2*r<=b else (b-r+1)*(b-r+2)
        if k>=size:
            k-=size
            continue
        if 2*r<=b:
            s,l=divmod(k,r+1)
        else:
            j=(isqrt(1+4*k)-1)//2
            a,swap=divmod(k-j*(j+1),2)
            s,l=a,a+r-j
            if swap:
                s,l=l,s
        return Transfer(n,s,l,n-r)
    raise ValueError('Unused label')


def join(n,b1,k1,b2,k2):
    return encode(decode(n,b1,k1).then(decode(n,b2,k2)),b1+b2)
