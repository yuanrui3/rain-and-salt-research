"""Exact translation and range checks, unrelated to the measured replay."""
from fractions import Fraction
from itertools import product
from math import floor


def nearest(x):
    return floor(x+Fraction(1,2))


def send(target,predictor):
    assert all(-7<=v<=7 for v in target)
    delta = tuple(x-y for x,y in zip(target,predictor,strict=True))
    if max(map(abs,delta))<=7:
        return 1,delta
    return 0,target


def receive(record,predictor):
    tag,words = record
    assert tag in (0,1) and max(map(abs,words))<=7
    return tuple(v+tag*k for v,k in zip(words,predictor,strict=True))


def run():
    codes = range(-7,8)
    for i,k in product(range(-56,57),codes):
        x = Fraction(i,8)
        assert k+nearest(x-k)==nearest(x)
        mismatch = k+round(x-k)!=round(x)
        assert mismatch==(i%8==4 and k%2==1)
    assert -7+min(7,nearest(7-(-7)))==0
    p = Fraction(1,4)
    assert p+nearest(0-p)==p!=nearest(0)
    for q in product(codes,repeat=2):
        for pred in product(codes,repeat=2):
            record = send(q,pred)
            assert receive(record,pred)==q
            assert record[0]==int(all(abs(x-y)<=7 for x,y in zip(q,pred)))
    assert send((0,7),(1,-7))==(0,(0,7))
    assert send((1,1),(2,3))!=send((1,1),(0,0))
    for step in (Fraction(1,16),Fraction(1,32),Fraction(1,64)):
        for prev,current in product(codes,repeat=2):
            p = round(prev*step*32)
            assert receive(send((current,),(p,)),(p,))==(current,)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
    print('PASS 1695 translations, 50625 vector pairs and 675 scale conversions')
