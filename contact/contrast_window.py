"""Final signed response to two starting states after a shared window."""
from math import isqrt


def count(cap):
    if type(cap) is not int or cap<0:
        raise ValueError('Invalid cap')
    return 1+cap*(cap+1)//2


def label(transfer):
    if not transfer.width:
        return 0
    high = transfer.start+transfer.width
    return 1+high*(high-1)//2+transfer.start


def interval(cap,k):
    if type(k) is not int or not 0<=k<count(cap):
        raise ValueError('Invalid label')
    if k==0:
        return 0,0
    high = (1+isqrt(8*(k-1)+1))//2
    return k-1-high*(high-1)//2,high


def response(cap,k,x,y):
    low,high = interval(cap,k)
    if any(type(v) is not int or not 0<=v<=cap for v in (x,y)):
        raise ValueError('Invalid inputs')
    def clipped(a):
        return min(high,max(low,a))
    return clipped(x)-clipped(y)
