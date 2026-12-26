"""Exact integer transfers for clipping, addition and floor halving."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Steps:
    cap: int
    low: int
    jumps: int
    first: int
    stride: int

    def __post_init__(self):
        n,l,w,t,p = self.cap,self.low,self.jumps,self.first,self.stride
        if (any(type(v) is not int for v in (n,l,w,t,p)) or not 0<=l<=l+w<=n
            or p<1 or p&(p-1) or (w<2 and p!=1)
            or (not w and t!=0) or (w and not 1<=t<=t+(w-1)*p<=n)):
            raise ValueError('Invalid staircase')

    def __call__(self,x):
        if type(x) is not int or not 0<=x<=self.cap:
            raise ValueError('Outside domain')
        return self.low+min(self.jumps,max(0,1+(x-self.first)//self.stride))

    def then(self,g):
        if self.cap!=g.cap:
            raise ValueError('Different caps')
        low = g(self.low)
        width = g(self.low+self.jumps)-low
        if not width:
            return Steps(self.cap,low,0,0,1)
        threshold = g.first+(low-g.low)*g.stride
        first = self.first+(threshold-self.low-1)*self.stride
        p = self.stride*g.stride if width>1 else 1
        return Steps(self.cap,low,width,first,p)


def add(n,d):
    if type(d) is not int:
        raise ValueError('Integer steps required')
    w = max(0,n-abs(d))
    return Steps(n,max(0,min(n,d)),w,1+max(0,-d) if w else 0,1)


def halve(n):
    return Steps(n,0,n//2,2 if n>=2 else 0,2 if n>=4 else 1)
