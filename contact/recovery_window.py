"""Exact composition for prescribed integer changes with a floor and a cap."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Transfer:
    cap: int
    start: int
    low: int
    width: int

    def __post_init__(self):
        n,s,l,w = self.cap,self.start,self.low,self.width
        if (any(type(v) is not int or v<0 for v in (n,s,l,w)) or
                max(s,l)+w>n or (w==0 and s!=0)):
            raise ValueError('Invalid transfer')

    def __call__(self,x):
        if type(x) is not int or not 0<=x<=self.cap:
            raise ValueError('Invalid input state')
        return self.low+min(self.width,max(0,x-self.start))

    def then(self,b):
        if self.cap != b.cap:
            raise ValueError('Different caps')
        lo = b(self.low)
        width = b(self.low+self.width)-lo
        start = self.start+max(0,b.start-self.low) if width else 0
        return Transfer(self.cap,start,lo,width)


def window(cap,changes):
    result = Transfer(cap,0,0,cap)
    for d in changes:
        if type(d) is not int:
            raise ValueError('Expected integer change')
        width = max(0,cap-abs(d))
        step = Transfer(cap,max(0,-d) if width else 0,min(cap,max(0,d)),width)
        result = result.then(step)
    return result


def size(cap):
    if type(cap) is not int or cap<0:
        raise ValueError('Invalid cap')
    return cap+1+cap*(cap+1)*(2*cap+1)//6


def index(f):
    if not f.width:
        return f.low
    side = f.cap-f.width+1
    return f.cap+1+(side-1)*side*(2*side-1)//6+side*f.start+f.low


def decode(cap,k):
    if type(k) is not int or not 0<=k<size(cap):
        raise ValueError('Out of range')
    if k<=cap:
        return Transfer(cap,0,k,0)
    k -= cap+1
    lo,hi = 1,cap
    while lo<hi:
        mid = (lo+hi)//2
        if k < mid*(mid+1)*(2*mid+1)//6:
            hi = mid
        else:
            lo = mid+1
    s,l = divmod(k-(lo-1)*lo*(2*lo-1)//6,lo)
    return Transfer(cap,s,l,cap-lo+1)
