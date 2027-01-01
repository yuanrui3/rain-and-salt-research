"""Exact probabilities for a pair of projected caps in one radial bin."""
from fractions import Fraction as F


def check():
    a,b,c=(F(32*v,100) for v in (39,40,61))
    assert int(a)==int(b)==12 and int(c)==19
    p,q=a-12,b-12
    assert p==F(12,25) and q==F(4,5)
    for both in (p,p*q,p+q-1):
        rev=p-both
        correct=q-both
        tie=1-rev-correct
        assert min(both,rev,correct,1-p-q+both)>=0
        assert rev+tie/2==F(17,50)
        var=(correct+rev)-(q-p)**2
        print('joint high',both,'wrong',rev,'tie',tie,'variance in count units',var)
    assert int(a)+1<int(c)
    # Separately verify the small overlapping-event arithmetic.
    single=4*3+6*9+1
    double=6
    assert single==67 and 2*single-double==128
    assert 32**4-(8**4-16*single)*(4**4-128)==661504
    print('PASS fixed marginal controls and small family count')


if __name__=='__main__':
    assert __debug__
    check()
