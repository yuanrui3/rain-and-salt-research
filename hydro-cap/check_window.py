"""Small integer histograms and scalar bounds. No simulation or data."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, factorial
from pathlib import Path


def rank(n):
    # Direct rows of the count histogram matrix. Integer elimination over Q.
    words=list(product((0,1),repeat=n))
    pivots={}
    for i,j in combinations(range(n+1),2):
        for k in range(j-i+1):
            row=[int(sum(word[i:j])==k) for word in words]
            for col,v in enumerate(row):
                if not v:
                    continue
                if col not in pivots:
                    pivots[col]=row
                    break
                prev=pivots[col]
                row[:]=[prev[col]*x-v*y for x,y in zip(row,prev)]
    return len(pivots)


def check():
    assert __debug__
    A='0100 1101 1010 0011 0001 0001 0001'.split()
    B='0010 1011 1100 0101 0001 0001 0001'.split()
    assert len(A)==len(B)==7
    for i,j in combinations(range(5),2):
        a,b=(Counter(x[i:j] for x in law) for law in (A,B))
        assert (a==b)==(j-i<4)
        assert sorted(x[i:j].count('1') for x in A)==sorted(x[i:j].count('1') for x in B)
    for i,j in combinations(range(4),2):
        assert sorted(x[i]+x[j] for x in A)==sorted(x[i]+x[j] for x in B)
    assert [sum(x[0]+x[1]+x[3]=='111' for x in law) for law in (A,B)]==[1,0]
    assert [rank(n) for n in range(1,5)]==[1+n+comb(n+1,3) for n in range(1,5)]==[2,4,8,15]
    C=F('59.4')
    X=C-8
    hi=sum(F(-1,48)**j/factorial(j) for j in range(5))
    lo=hi-F(1,48)**5/factorial(5)
    assert 0<lo<hi<1 and X<lo*C and 8-3*C*(1-lo)>4
    for power,rounded in ((2,F('3.441')),(1,F('3.279'))):
        def deficit(r):
            return C-r**3*X-8*r**power
        assert rounded-F(1,2000)<deficit(hi)<deficit(lo)<rounded+F(1,2000)
    assert 270<300
    good={'0010','0001'}
    pa,pb=(F(sum(x in good for x in law),7) for law in (A,B))
    assert pa==1-4*(pb-pa) and 1-2*pa==2*pb-1==F(1,7)
    text=Path(__file__).with_name('Window.md').read_text()
    for a,b in zip(A[:5],B[:5]):
        assert f'| {a} | {b} |' in text
    assert all(s in text for s in ('3.441','3.279','1/7','1/14'))
    print('PASS 10 windows, 6 pairs, one missing dimension and sharp margin')


if __name__=='__main__':
    check()
