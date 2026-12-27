"""Exact product ranges for reporting intermediate depths."""
from math import prod
from functools import lru_cache
from marked_sequence import aggregate


@lru_cache(None)
def count(n,length):
    return sum(aggregate(n,length-1))


def cost(n,lengths):
    return prod(count(n,m) for m in lengths)


@lru_cache(None)
def extremes(n,length,parts,high):
    if parts==1:
        return count(n,length),(length,)
    options = []
    for m in range(1,length-parts+2):
        value,tail = extremes(n,length-m,parts-1,high)
        options.append((count(n,m)*value,(m,*tail)))
    return min(options,key=lambda v:(-v[0] if high else v[0],v[1]))


def main():
    for visits in (0,1,2,4,8,16,32,64):
        parts = visits+1
        a,r = divmod(65,parts)
        balanced = (a,)*(parts-r)+(a+1,)*r
        lo,x = extremes(255,65,parts,False)
        hi,y = extremes(255,65,parts,True)
        mid = cost(255,balanced)
        assert lo<=mid<=hi
        print('bits',visits,*[(v-1).bit_length() for v in (lo,mid,hi)])
        print('min',lo,*x)
        print('max',hi,*y)


if __name__=='__main__':
    main()
