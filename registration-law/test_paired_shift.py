"""Independent tent values, exact binomial tails and paired decision controls."""
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
from io import StringIO
from contextlib import redirect_stdout
import paired_shift as a


def tail(n,p,start,end):
    u,v = p.numerator,p.denominator
    return F(sum(comb(n,k)*u**k*(v-u)**(n-k) for k in range(start,end+1)),v**n)


def checks(fields,grid):
    def at(i,j):
        return tuple(sum(max(0,128-abs(i-128-128*x))*max(0,128-abs(j-128-128*y))*z
                         for (x,y),z in f.items()) for f in fields)
    values = [[at(i,j) for j in range(257)] for i in range(257)]
    examples = {}
    for i,j in product(range(256),repeat=2):
        signs = [values[i+x][j+y] for x,y in product(range(2),repeat=2)]
        flags = all(max(c)<0 for c in zip(*signs)),all(min(c)<0 for c in zip(*signs))
        assert flags==grid[i][j]
        examples[flags] = (i,j)
    yes,no,maybe = examples[True,True],examples[False,False],examples[False,True]
    p = F(9292497,33554432)-F(1,10)
    q = F(18599461,67108864)+F(1,10)
    for n in (32,64,128,256,512):
        l,h = a.limits(n)
        assert tail(n,p,0,l)<=F(1,40)<tail(n,p,0,l+1)
        assert tail(n,q,h,n)<=F(1,40)<tail(n,q,h-1,n)
        assert a.power(n,l,F(3,25))==tail(n,F(3,25),0,l)
        assert a.power(n,n-h,F(14,25))==tail(n,F(11,25),h,n)
        assert a.decide(grid,[maybe]*l+[no]*(n-l))=='below'
        assert a.decide(grid,[maybe]*(l+1)+[no]*(n-l-1))=='unresolved'
        assert a.decide(grid,[yes]*h+[maybe]*(n-h))=='above'
        assert a.decide(grid,[yes]*(h-1)+[maybe]*(n-h+1))=='unresolved'
    for bad in ([yes]*33,[(True,1)]*32,[(0,-1)]*32,[(256,0)]*32):
        try:
            a.decide(grid,bad)
        except ValueError:
            continue
        raise AssertionError('invalid record')
    # A point mass on x=0 gives an exact tie for the field -x.
    toy = [{(i,j):-i for i,j in product((-1,0,1),repeat=2)}]*4
    assert a.envelopes(toy,1,-1)[0][1][1]==1
    assert a.closed(toy,1)[1][1]==(False,True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    buf = StringIO()
    with redirect_stdout(buf):
        a.report(checks)
    print(buf.getvalue(),end='')
    assert buf.getvalue() in Path(__file__).with_name('PairedShift.md').read_text()
