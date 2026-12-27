"""Join four-bit decisions and test fixed groups of base-13 digits."""
from itertools import product
from functools import reduce
from random import Random
from gap_reset import bank,compact,compose,POINTS

MASKS = tuple(i for i in range(16) if i not in (6,7,14))


def mul(x,y):
    top = (y&3 if x&1 else 0)|(y>>2 if x&2 else 0)
    bottom = (y&3 if x&4 else 0)|(y>>2 if x&8 else 0)
    return top+4*bottom


def literal(x,y):
    return sum(1<<(2*i+j) for i,j in product(range(2),repeat=2)
               if any((x>>(2*i+k))&1 and (y>>(2*k+j))&1 for k in range(2)))


def algebra():
    for x,y in product(MASKS,repeat=2):
        assert mul(x,y)==literal(x,y) and mul(x,y) in MASKS
        assert mul(9,x)==mul(x,9)==x and mul(0,x)==mul(x,0)==0
        for z in MASKS:
            assert mul(mul(x,y),z)==mul(x,mul(y,z))
    assert mul(1,2)!=mul(2,1)
    known = bank()
    joins = 0
    for s,t,u in product(POINTS,repeat=3):
        for (_,x),(_,y) in product(known[s,t],known[t,u]):
            assert mul(compact(s,t,x),compact(t,u,y))==compact(s,u,compose(x,y))
            joins += 1
    # Incompatible segments at cap four force different absolute readings.
    def readings(x,y):
        return {z for z in range(5) if abs(x-z)<=1 and abs(y-z)<=1}
    left,right = readings(0,2),readings(2,4)
    assert left=={1} and right=={3} and left.isdisjoint(right)
    assert mul(1,1)==1
    print('products triples compatible_joins',169,2197,joins)


def width(n):
    return (13**n-1).bit_length()


GROUP = next(k for k in range(1,16) if width(k)<4*k)


def pack(xs):
    bits = []
    for j in range(0,len(xs),GROUP):
        group = xs[j:j+GROUP]
        v = 0
        for x in group:
            v = 13*v+MASKS.index(x)
        bits.append(format(v,f'0{width(len(group))}b'))
    s = ''.join(bits)
    return int(s+'0'*(-len(s)%8),2).to_bytes((len(s)+7)//8,'big')


def read(data,n,i):
    if not 0<=i<n:
        raise IndexError(i)
    q,k = divmod(i,GROUP)
    p = q*width(GROUP)
    length = min(GROUP,n-q*GROUP)
    end = p+width(length)
    stop = (end+7)//8
    v = (int.from_bytes(data[p//8:stop],'big')>>(8*stop-end))%(1<<width(length))
    if v>=13**length:
        raise ValueError('unused group word')
    return MASKS[v//13**(length-1-k)%13]


def check(xs):
    n = len(xs)
    data = pack(xs)
    q,r = divmod(n,GROUP)
    assert len(data)==(q*width(GROUP)+width(r)+7)//8
    restored = [read(data,n,i) for i in reversed(range(n))][::-1]
    assert restored==xs
    assert reduce(mul,restored,9)==reduce(literal,xs,9)
    return len(data)


def main():
    algebra()
    for k in range(1,GROUP+1):
        for xs in product(MASKS,repeat=k):
            check(list(xs))
    print('group width words',GROUP,width(GROUP),13**GROUP)
    rng = Random(901)
    n = 1024
    for xs in [[MASKS[i%13] for i in range(n)],[rng.choice(MASKS) for _ in range(n)]]:
        print('blocks raw_bytes packed_bytes',n,n//2,check(xs))


if __name__=='__main__':
    main()
