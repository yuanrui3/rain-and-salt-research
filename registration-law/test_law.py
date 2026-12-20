"""Exhaustive assignments, analytic translated fields and rejection controls."""
from fractions import Fraction as Q
from itertools import product, permutations
from random import Random

from assignment import certify, interval, minimum
from cells import solve, envelopes


def brute(c):
    n = len(c)
    vals = [sum(c[i][j] for i,j in enumerate(p)) for p in permutations(range(n))]
    lo,hi = interval(c,c,4)
    assert lo==(Q(min(vals),4*n),)*2 and hi==(Q(max(vals),4*n),)*2


def reject(fun,*args):
    try:
        fun(*args)
    except (ValueError,ArithmeticError):
        return
    raise AssertionError('expected rejection')


def field(f):
    return {(x,y):f(x,y) for x,y in product((-1,0,1),repeat=2)}


def examples():
    for n in (2,4,8):
        zero,one,half,quarter = (0,0),(1,1),(Q(1,2),)*2,(Q(1,4),)*2
        general,symmetric,iid = solve(*envelopes([field(lambda x,y:x*y)],n,1))
        assert (general,symmetric,iid)==((zero,one),(half,half),half)
        center = [field(lambda x,y:1-2*abs(x)),field(lambda x,y:1-2*abs(y))]
        assert solve(*envelopes(center,n,1))==((zero,half),(zero,half),quarter)
        assert solve(*envelopes(center,n,-1))==((zero,half),(zero,half),quarter)
        null = [field(lambda x,y:0)]
        assert solve(*envelopes(null,n,1))==((zero,zero),(zero,zero),zero)
        p = field(lambda x,y:x-y)
        general,_,iid = solve(*envelopes([p],n,1))
        # A diagonal law attains zero. The upper envelope counts every
        # diagonal cell, and even the cyclic permutation pays for one.
        assert general==((0,Q(1,2*n)),(1-Q(1,2*n),1))
        assert iid==(Q(1,2)-Q(1,4*n),Q(1,2)+Q(1,4*n))
        assert solve(*envelopes([p,field(lambda x,y:y-x)],n,1))[0]==(zero,(0,1))
    reject(envelopes,[{}],1,1)
    reject(envelopes,[p],0,1)
    reject(envelopes,[p],1,0)


def checks():
    for n,m in ((2,5),(3,2)):
        for z in product(range(m),repeat=n*n):
            brute([z[i:i+n] for i in range(0,len(z),n)])
    rng = Random(5304)
    for n in range(3,8):
        for _ in range(10):
            brute([[rng.randrange(5) for col in range(n)] for row in range(n)])
    cost = [[0,2],[3,0]]
    reject(certify,cost,[0,0],[0,0],[0,0])
    reject(certify,cost,[1,0],[0,0],[0,0])
    reject(certify,cost,[0,1],[1,-1],[0,0])
    reject(minimum,[[0,2]])
    reject(minimum,[[False]])
    reject(interval,[[1]],[[0]])
    examples()
    print('PASS 1187 exact assignment comparisons, analytic couplings and corrupted certificates')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    checks()
