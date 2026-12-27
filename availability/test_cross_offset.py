"""Independent rational checks before scoring any shading."""
from fractions import Fraction as Q
from itertools import product
import numpy as np
from cross_offset import credit, terms


def check():
    vals = [Q(0),Q(1,3),Q(2,3),Q(1,10**210),Q(10**60)]
    vals += [-x for x in vals[1:]]
    pairs = list(product(vals,repeat=2))
    s,r = np.array(pairs,dtype=object).T
    expected = [abs(a)+abs(b)-abs(a+b) for a,b in pairs]
    assert credit(s,r).tolist()==expected
    assert credit(np.array([-1e-210]),np.array([2e-210]))[0]==2e-210
    for a,b,c in product(vals,repeat=3):
        assert abs(a+b)-abs(a+c)==abs(b)-abs(c)-credit(a,b).item()+credit(a,c).item()
    y = np.zeros((2,64,3))
    x = y+.5
    bn,bl,tn,tl,cn,cl = terms(y,x,y-.25,x+.125)
    for v,expected in zip((bn,bl,tn,tl,cn,cl),(.75,.125,.25,.625,1.,0.),strict=True):
        assert np.all(v==expected)


if __name__=='__main__':
    check()
    print('PASS 81 rational pairs, 729 triples, tiny opposite signs and endpoint controls')
