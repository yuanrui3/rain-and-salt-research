"""Exact change in mean squared interaction for a single break in slope."""
from collections import defaultdict
from fractions import Fraction as F

from ranking import LO, HI, realize
from triangle import optimize


def replay(arm,k,t):
    a,b = realize(k)
    total = F(0)
    for signal,mask in arm:
        # Evaluate the piecewise law independently of the hinge representation.
        y = [F(9,100)+m*(a*f if f<=t else a*t+b*(f-t))
             for f,m in zip(signal,mask,strict=True)]
        total += ((y[2]-y[3])-(y[0]-y[1]))**2
    return total/len(arm)


def outer(x,c,d):
    return x*x,x*c,-x*d,c*c,-c*d,d*d


def sweep(left,right):
    """Remove all threshold ties together and replace only affected row moments."""
    assert len(left)==len(right)>0
    assert all(u[1]==v[1] for u,v in zip(left,right,strict=True))
    events = defaultdict(dict)
    state = []
    sums = [F(0)]*6
    def update(sign,x,c,d):
        for i,val in enumerate(outer(x,c,d)):
            sums[i] += sign*val
    for sign,arm in ((-1,left),(1,right)):
        for f,m in arm:
            w = (-m[0],m[1],m[2],-m[3])
            x = sum(u*v for u,v in zip(f,w,strict=True))
            for val,weight in zip(f,w,strict=True):
                bucket = events[val]
                bucket[len(state)] = bucket.get(len(state),0)+weight
            state.append((sign,x,x,sum(w)))
            update(sign,x,x,sum(w))
    levels = sorted(set(events)|{F(0),F(1)})
    assert levels[0]==0 and levels[-1]==1
    for l,h in zip(levels,levels[1:]):
        for pos,w in events[l].items():
            sign,x,c,d = state[pos]
            update(-sign,x,c,d)
            state[pos] = sign,x,c-l*w,d-w
            update(*state[pos])
        yield l,h,tuple(v/len(left) for v in sums)


def bounds(left,right,oracle):
    buckets = {LO:[],HI:[]}
    count = 0
    for l,h,p in sweep(left,right):
        assert oracle.pop((l,h))==p
        count += 1
        for K,points in buckets.items():
            points.extend(optimize(p,K,l,h))
    assert not oracle and count
    buckets[None] = buckets[LO]+buckets[HI]
    return count,{key:(min(points),min(points,key=lambda x:(-x[0],x[1:])))
                  for key,points in buckets.items()}
