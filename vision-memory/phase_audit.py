"""Conditional expectation over copy link patterns, independent of the transition code."""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb
from pathlib import Path


def conditional(phase,k):
    errors = positive = miss = count = 0
    recovery = ('1100','0000') if phase=='early' else ('1110','1000')
    patterns = ('1111',)*3 + recovery + ('0000',)
    for links in combinations((1,2,3),k):
        for draws in product(range(4),repeat=4-k):
            count += 1
            source = iter(draws)
            flags = []
            for j in range(4):
                flags.append(flags[-1] if j in links else int(next(source)==0))
            for i,bits in enumerate(patterns):
                a,b,c,d = (int(bit)^flip for bit,flip in zip(bits,flags))
                vote = bool((d and a+b+c) or a*b*c)
                errors += (8*a+12*b+18*c+27*d-65*int(i<3))**2
                miss += i<3 and not vote
                positive += i in (3,4) and vote
    assert count==comb(3,k)*4**(4-k)
    return F(errors,count*6*65**2),F(miss,count*3),F(positive,count*2)


def expected(values,r):
    return sum(comb(3,i)*r**i*(1-r)**(3-i)*v for i,v in enumerate(values))


def check():
    text=Path(__file__).with_name('PhaseTable.md').read_text()
    rows=[tuple(map(str.strip,line.strip('|').split('|'))) for line in text.splitlines()
          if '| recent |' in line]
    for phase in ('early','late'):
        metrics = tuple(zip(*(conditional(phase,k) for k in range(4))))
        for name,v in zip(('loss','miss','post'),metrics):
            print(phase,name,*v,flush=True)
        sample=[row for row in rows if row[0]==phase]
        assert tuple(F(row[1]) for row in sample)==(0,F(1,2),F(9,10),1)
        for row in sample:
            assert tuple(expected(v,F(row[1])) for v in metrics)==tuple(map(F,row[3:6]))
        loss,miss,post = metrics
        assert max(miss)<=F(1,4)
        if phase=='late':
            assert min(post)>F(1,4)
        else:
            assert max(post)<=F(1,4)
            assert all(a<b for a,b in zip(loss,loss[1:]))
            assert loss[0]<F(3,16)<loss[3]
            l,h = 0,10000
            while h-l>1:
                mid = (l+h)//2
                if expected(loss,F(mid,10000))<F(3,16):
                    l=mid
                else:
                    h=mid
            assert expected(loss,F(l,10000))<F(3,16)<expected(loss,F(h,10000))
            assert (l,h)==(6078,6079)
            print('unique early Brier crossing in ten-thousandths',l,h)
    print('PASS eight grid comparisons including misses and post-clear rates')


if __name__=='__main__':
    assert __debug__
    check()
