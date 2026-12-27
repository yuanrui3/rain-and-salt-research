"""Count differing midpoint decisions for arbitrary starts under a common block."""
from bisect import bisect_right
from fractions import Fraction
from functools import lru_cache
from quiet_order import BITS,SIZE


def inverse(k,g):
    # At a half tie, k wins against k-1 exactly when k is even.
    return (4*k-2+k%2-g+2)//3


def cuts(bits):
    if bits:
        s = 1<<bits
        @lru_cache(None)
        def pull(t,word,k):
            if k<=0 or k>s:
                return None
            if t==0:
                return k
            return pull(t-1,word>>1,inverse(k,s*(word&1)))
    def walk(t,word,z,row):
        if bits:
            x = pull(t,word,s//2)
        else:
            num = 4**t-2*z
            den = 2*3**t
            x = Fraction(num,den) if 0<num<=den else None
        row = row+(x,)
        if t==17:
            yield row
        else:
            yield from walk(t+1,2*word,3*z,row)
            yield from walk(t+1,2*word+1,3*z+4**t,row)
    yield from walk(0,0,0,())


def query(keys,lo,hi):
    assert lo<=hi
    return bisect_right(keys,hi)-bisect_right(keys,lo)


def report(check=None):
    for b in BITS:
        unique = set()
        total = different = maxlen = maxdiff = 0
        for i,row in enumerate(cuts(b)):
            keys = tuple(sorted(x for x in row if x is not None))
            if check:
                check(b,i,row,keys)
            unique.add(keys)
            n,m = len(keys),len(set(keys))
            total += n
            different += m
            maxlen,maxdiff = max(maxlen,n),max(maxdiff,m)
        assert i+1==SIZE
        print(b,Fraction(total,SIZE),maxlen,Fraction(different,SIZE),maxdiff,len(unique))


if __name__=='__main__':
    report()
