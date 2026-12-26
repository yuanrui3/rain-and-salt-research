"""Rational small-codebook checks. Inputs are Fractions and outputs are vectors."""
from fractions import Fraction as F
from itertools import product
from math import inf


def code(x, n):
    return int(n*x+F(1,2))


def distance(x, k, n):
    return max(F(0), F(2*k-1,2*n)-x, x-F(2*k+1,2*n))


def ratio(num, den):
    return F(num,den) if den else (inf if num else F(0))


def local(x, table):
    n = len(table)-1
    origin = table[code(x,n)]
    return max(ratio(sum((a-b)**2 for a,b in zip(v,origin)),distance(x,k,n)**2)
               for k,v in enumerate(table))


def output2(indices, tables):
    vectors = [table[k] for table,k in zip(tables,indices)]
    return sum(((c-d)-(a-b))**2 for a,b,c,d in zip(*vectors))


def joint(x, tables, weights):
    n = len(tables[0])-1
    return max(ratio(output2(idx,tables),
                     sum(w*distance(v,k,n)**2 for w,v,k in zip(weights,x,idx)))
               for idx in product(range(n+1),repeat=4))


def test():
    hump = ((0,), (1,), (0,))
    flat = ((0,), (0,), (1,))
    assert local(F(1,2),hump) == 16
    assert local(F(1,4),hump) == inf and local(F(1,4),flat) == 4
    assert local(F(0),hump) == local(F(1),hump) == 16
    # A zero jump at an exact threshold need not force an infinite ratio.
    assert local(F(1,4),((1,),)*3) == 0
    equal = (F(1,4),)*4
    mid = (F(1,2),)*4
    assert joint(mid,(hump,)*4,equal) == 128 < 4*16*4
    y = (F(3,4), F(1,2), F(1,2), F(3,4))
    assert output2([code(v,2) for v in y],(hump,)*4) == 4
    assert sum((v-F(1,2))**2 for v in y)/4 == F(1,32)
    assert joint((F(1,4),)*4,(hump,)*4,equal) == inf
    # Distinct vectors with tied nearest codes. Check against direct input samples.
    tables = (((0,0),(1,2),(-1,1)), ((2,0),(0,0),(2,0)))*2
    x = (F(1,2),F(1,8))*2
    weights = (F(1,10),F(2,10),F(3,10),F(4,10))
    sharp = joint(x,tables,weights)
    assert 0 < sharp <= sum(local(v,t)/w for v,t,w in zip(x,tables,weights))
    grid = [F(i,8) for i in range(9)]
    for y in product(grid, repeat=4):
        # Independent nearest-code rule with ties resolved upward.
        indices = [sum(v >= b for b in (F(1,4),F(3,4))) for v in y]
        cost = sum(w*(u-v)**2 for w,u,v in zip(weights,x,y))
        assert output2(indices,tables) <= sharp*cost
    for j in range(3,15):
        eps = F(1,2**j)
        assert code(F(1,4)-eps,2) == 0 and code(F(1,4)+eps,2) == 1
        assert equal[2]*(2*eps)**2 == eps**2


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
