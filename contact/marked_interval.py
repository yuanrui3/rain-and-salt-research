"""Update the response interval using only decoded fields."""
from marked_merge import combine


def lower(n,r,k):
    a,w,c = r
    if k<=c:
        return 0
    if k>c+w:
        return n+1
    return a+k-c


def join(n,x,y):
    if (len(x),len(y)) not in ((5,3),(3,5)):
        raise ValueError('expected exactly one marked record')
    f,g = x[:3],y[:3]
    if len(x)==5:
        t,u = x[3:]
        b,h,_ = g
        lo = max(t,lower(n,f,b))
        hi = min(u,lower(n,f,b+h))
    else:
        t,u = y[3:]
        lo,hi = lower(n,f,t),lower(n,f,u)
    if lo>=hi:
        lo = hi = n+1
    return (*combine(f,g),lo,hi)
