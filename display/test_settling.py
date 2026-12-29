"""Independent finite recurrence and subset checks."""
from fractions import Fraction as F
from itertools import product
from math import floor
from settling import signals,table,inspect,COUNTS,MODES

def simulate(z):
    p,q=z.numerator,z.denominator
    # Unrounded feedback represented by a numerator over 2^j q.
    exact=[i*q for i in range(256)]
    discrete=list(range(256))
    for j in range(1,65):
        exact=[v+p*(1<<(j-1)) for v in exact]
        discrete=[(v*q+p+q)//(2*q) for v in discrete]
        if j in COUNTS:
            den=(1<<j)*q
            codes=tuple((v+den//2)//den for v in exact)
            assert codes==table(z,j,'final')
            assert tuple(discrete)==table(z,j,'each')
            assert 0<=min(codes)<=max(codes)<=255
            assert 0<=min(discrete)<=max(discrete)<=255

def oracle(samples,n,mode,common):
    parts=[]
    for row in samples:
        cols=[table(z,n,mode) for z in row]
        if common:
            options={(cols[0][i],cols[1][i],cols[2][i]) for i in range(256)}
        else:
            options=product(*[sorted(set(col)) for col in cols])
        parts.append({(abs(r-a),abs(r-b)) for r,a,b in options})
    return {(a+c)-(b+d) for (a,b),(c,d) in product(*parts)}

def main():
    assert __debug__
    lamps=list(signals())
    assert len(lamps)==9
    for _,samples in lamps:
        assert len(samples)==2
        for row in samples:
            for z in row:simulate(z)
        for n,mode in product(COUNTS,MODES):
            fixed,_,sets=inspect(samples,n,mode)
            assert sets==[oracle(samples,n,mode,shared) for shared in (True,False)]
            for k in (0,1):
                assert min(sets[k])<=max(sets[k])
    for z in (F(0),F(1),F(255,2),F(255)):simulate(z)
    for n in COUNTS:
        assert set(table(F(255,2),n,'final'))=={127,128}
        assert set(table(F(255,2),n,'each'))=={127,128}
    assert floor(F(255,2)+F(1,2))==128
    print('PASS 54 material samples and four controls, all initial bytes, three draw counts, two history rules')
if __name__=='__main__':main()
