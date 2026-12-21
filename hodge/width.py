"""Exact signed lighting comparisons over centred square widths."""
from fractions import Fraction as F
from math import comb
from itertools import product
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'area-average'))
from isolate import poly,value,isolate,sign
from quadrants import integer,sample,UNIT

LEFT,RIGHT = F(2,5),F(3,5)


def restrict(p,a,b):
    return poly(sum(p[j]*comb(j,i)*a**(j-i)*(b-a)**i for j in range(i,len(p)))
                for i in range(len(p)))


def strict(p):
    roots,signs = isolate(p)
    return not roots and signs==(-1,)


def certificate(p):
    p = poly(p)
    if len(p)>5:
        raise ValueError('at most quartic')
    inside = strict(restrict(p,LEFT,RIGHT))
    bits = 24
    while True:
        roots,signs = isolate(p,bits)
        if all(not a<=t<=b or value(p,t)==0 for a,b,_ in roots for t in (LEFT,RIGHT)):
            break
        bits += 8
    exact = value(p,LEFT)<0 and not any(a<=RIGHT and b>=LEFT for a,b,_ in roots)
    assert inside==exact
    return inside,not roots and signs==(-1,),roots,signs


def loss(pred,ref):
    if pred.shape!=ref.shape or pred.shape[:3]!=(2,17,13) or pred.ndim!=4 or not pred.shape[3]:
        raise ValueError('expected two registered light fields')
    a,b = integer(pred),integer(ref)
    error = (a[1]-a[0])-(b[1]-b[0])
    c = error[1:-1,1:-1]
    e = error[2:,1:-1]+error[:-2,1:-1]+error[1:-1,2:]+error[1:-1,:-2]
    d = error[2:,2:]+error[2:,:-2]+error[:-2,2:]+error[:-2,:-2]
    basis = (64*c,8*(e-4*c),d-2*e+4*c)
    coeff = [0]*5
    for i,v in enumerate(basis):
        for j,w in enumerate(basis):
            coeff[i+j] += int((v*w).sum())
    p = poly(F(k,c.size*(64*UNIT)**2) for k in coeff)
    def direct(field,n):
        pair = sum(sample(field,u,v) for u,v in product((-n,n),repeat=2))
        return pair[1]-pair[0]
    for n in range(5):
        delta = direct(a,n)-direct(b,n)
        assert value(p,F(n,4))==F(int((delta*delta).sum()),c.size*(1024*UNIT)**2)
    return p


def difference(p,q):
    from itertools import zip_longest
    return poly(x-y for x,y in zip_longest(p,q,fillvalue=F(0)))
