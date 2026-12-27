"""Exact byte-prefix blocks minimizing worst redundancy by frozen count."""
from fractions import Fraction as Q
from math import comb
from action_blocks import F,L,N


def sizes(n,f,l):
    return tuple(comb(n,k)*f**k*l**(n-k) for k in range(n+1))


def minimax(counts,cap,base=256):
    if not counts or min(counts)<1 or sum(counts)>base**cap:
        raise ValueError("empty or infeasible block alphabet")
    def lengths(t):
        out = []
        for mass in counts:
            j = cap
            while j and base**j>t*mass:
                j -= 1
            if base**j<mass or base**j>t*mass:
                return None
            out.append(j)
        if sum(v*base**(cap-j) for v,j in zip(counts,out))>base**cap:
            return None
        return tuple(out)
    candidates = sorted({Q(base**i,v) for v in counts for i in range(cap+1) if base**i>=v})
    left,right = -1,len(candidates)-1
    while right-left>1:
        mid = (left+right)//2
        if lengths(candidates[mid]) is None:
            left = mid
        else:
            right = mid
    return candidates[right],lengths(candidates[right])


def rank(block,f=F,l=L):
    if any(type(x)!=int or not 0<=x<f+l for x in block):
        raise ValueError('rank outside alphabet')
    k = sum(x<f for x in block)
    left,r = k,0
    for n,x in zip(range(len(block)-1,-1,-1),block):
        ways = sizes(n,f,l)
        frozen = ways[left-1] if left else 0
        if x<f:
            r += x*frozen
            left -= 1
        else:
            r += f*frozen+(x-f)*ways[left]
    return k,r


def restore(k,r,n=N,f=F,l=L):
    if not 0<=k<=n or not 0<=r<sizes(n,f,l)[k]:
        raise ValueError('invalid class or rank')
    out = []
    for remaining in reversed(range(n)):
        ways = sizes(remaining,f,l)
        frozen = ways[k-1] if k else 0
        if r<f*frozen:
            digit,r = divmod(r,frozen)
            out.append(digit)
            k -= 1
        else:
            digit,r = divmod(r-f*frozen,ways[k])
            out.append(f+digit)
    return tuple(out)


COUNTS = sizes(N,F,L)
RATIO,WIDTH = minimax(COUNTS,58)


def intervals():
    start,prev = 0,0
    for k in sorted(range(N+1),key=lambda k:(WIDTH[k],k)):
        w = WIDTH[k]
        start *= 256**(w-prev)
        yield k,w,start
        start += COUNTS[k]
        prev = w
    assert start<=256**prev


START = {k:v for k,w,v in intervals()}


def encode(block):
    if len(block)!=N:
        raise ValueError('expected one complete block')
    k,r = rank(block)
    return (START[k]+r).to_bytes(WIDTH[k],'big')


def read(data,pos=0):
    if type(data)!=bytes or type(pos)!=int or not 0<=pos<=len(data):
        raise ValueError('invalid input')
    for k,w,start in intervals():
        if pos+w>len(data):
            raise ValueError('truncated')
        r = int.from_bytes(data[pos:pos+w],'big')-start
        if 0<=r<COUNTS[k]:
            return restore(k,r),pos+w
    raise ValueError('unused prefix')


def spare():
    return 256**58-sum(v*256**(58-w) for v,w in zip(COUNTS,WIDTH))


BONUS = spare()//(255*256**11)


def liquid_first(block):
    """Offer the maximum number of 46-byte liquid words at the same minimax ratio."""
    if len(block)!=N:
        raise ValueError("one complete block required")
    k,r = rank(block)
    if k==0 and r<BONUS:
        return r.to_bytes(46,'big')
    w = WIDTH[k]
    # The original first BONUS words occupied BONUS 47-byte slots.
    offset = 255*BONUS*256**(w-47)
    return (START[k]+r+offset).to_bytes(w,'big')


def read_liquid_first(data,pos=0):
    if type(data)!=bytes or type(pos)!=int or not 0<=pos<=len(data)-46:
        raise ValueError("missing prefix")
    word = int.from_bytes(data[pos:pos+46],'big')
    if word<BONUS:
        return restore(0,word),pos+46
    for k,w,start in intervals():
        if pos+w>len(data):
            raise ValueError("truncated")
        r = int.from_bytes(data[pos:pos+w],'big')-start-255*BONUS*256**(w-47)
        if (BONUS if k==0 else 0)<=r<COUNTS[k]:
            return restore(k,r),pos+w
    raise ValueError("unused liquid-first prefix")
