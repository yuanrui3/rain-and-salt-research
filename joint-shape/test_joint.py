"""Exact finite-grid examples. No measurements."""
from fractions import Fraction as F
from itertools import combinations, product
from math import prod
from pathlib import Path
import sys

from check import verify, nonnegative, high_precision
from solver import optimize

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'angular-shape'))
from shape import Root, ONE, ZERO, NODES


def trial(x,y,unit):
    answer = optimize(x,y,unit)
    verify(x,y,answer,unit)
    high_precision(x,y,answer)
    return answer


def synthetic():
    x = list(map(F,range(5)))
    y = list(map(F,(1,1,1,2,3)))
    bounds = []
    for n in range(2,6):
        for ids in combinations(range(5), n):
            terms = [y[i]/prod(x[i]-x[j] for j in ids if i!=j) for i in ids]
            if sum(terms)<0:
                bounds.append(-sum(terms)/sum(map(abs,terms)))
    assert bounds==[F(1,16),F(1,13),F(1,11)]
    r,z,q = trial(x,y,F(1))
    assert r == F(1,10)
    independent = (r,[F(v,10) for v in (9,9,11,18,33)],[F(v,20) for v in (3,0,-6,4,-1)])
    verify(x,y,independent,F(1))
    assert trial(x,[v*F(7,29) for v in y],F(1))[0]==r
    for bad in [(r/2,z,q),(r,y,q),(r,z,[-v for v in q]),(r,z,q[:-1])]:
        try:
            verify(x,y,bad,F(1))
        except AssertionError:
            continue
        raise AssertionError('invalid certificate accepted')
    for nodes,values in [(x,y[:-1]),(x,[F(0)]*5),(x[::-1],y),(x[:4]+[x[3]],y)]:
        try:
            optimize(nodes,values,F(1))
        except ValueError:
            continue
        raise AssertionError('invalid problem accepted')
    for n in (3,4):
        for seq in product(map(F,range(1,6)),repeat=n):
            trial(x[:n],seq,F(1))
    for k in range(7):
        vector = [prod((a-t for t in NODES[:k]),start=ONE) for a in NODES]
        nonnegative(NODES,vector,ZERO)
    for y in ([ONE]*7,[ONE+t*t for t in NODES]):
        assert trial(NODES,y,ONE)[0]==ZERO
    for seq in ((1,1,1,2,3,4,6),(7,1,6,2,5,3,4),(1,2,4,8,16,32,64)):
        trial(NODES,[Root(F(v)) for v in seq],ONE)
    print('PASS separate 1/11 vs joint 1/10, 750 small sweeps, 7 bases and 4 rejected witnesses')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    synthetic()
