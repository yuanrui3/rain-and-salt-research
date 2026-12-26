"""Encode a contrast for one known ordered pair and shared clipped changes."""


def classes(n,d):
    if type(n) is not int or type(d) is not int or not 0<=d<=n:
        raise ValueError('Invalid cap or starting distance')
    return 1+d*(2*n+1-d)//2


def encode(n,d,low,high):
    classes(n,d)
    if any(type(x) is not int for x in (low,high)) or not 0<=low<=high<=n or high-low>d:
        raise ValueError('Invalid current pair')
    return 0 if low==high else classes(n,high-low-1)+low


def endpoints(n,d,k):
    if type(k) is not int or not 0<=k<classes(n,d):
        raise ValueError('Invalid label')
    if k==0:
        return 0,0
    a,b = 1,d
    while a<b:
        m = (a+b)//2
        if k<classes(n,m):
            b = m
        else:
            a = m+1
    low = k-classes(n,a-1)
    return low,low+a


def advance(n,d,k,delta):
    if type(delta) is not int:
        raise ValueError('Integer change required')
    a,b = endpoints(n,d,k)
    return encode(n,d,min(n,max(0,a+delta)),min(n,max(0,b+delta)))
