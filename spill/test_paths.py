"""Exhaustive binary derivatives on invented matrices. No trained weights."""
from fractions import Fraction as F
from itertools import product
from math import hypot, isclose

import numpy as np

from paths import bounds, coefficients, RANGE2, neural2


def check_matrices():
    choices = tuple(product((0,1),repeat=2))
    total = 0
    for a,b,c,d in product(range(-2,3),repeat=4):
        absolute,centered = bounds(((a,b),(c,d)))
        worst = max(abs(x*(a*s+b*t)+y*(c*s+d*t))
                    for (x,y),(s,t) in product(choices,repeat=2))
        assert worst<=centered<=absolute
        if min(a,b,c,d)>=0 or max(a,b,c,d)<=0:
            assert worst==centered==absolute
        total += 1
    assert bounds(((1,-1),(-1,1)))==(4,1)
    return total


def check_network():
    stub = {'w1':np.array([[100,100],[.5,-.5]]),
            'w2':np.array([[1,-1],[1,-1]]),
            'w3':np.array([[1,0,1],[1,0,-1]])}
    assert coefficients(stub)==((4,1),(0,0),(4,2))
    assert neural2([0,0,0])['roughness']==RANGE2['roughness']


def check_range():
    x = .14*1.5
    p,q = tuple(s*x/hypot(x,x,1) for s in (-1,1))
    assert isclose(2*(p-q)**2,float(RANGE2['normal']),rel_tol=1e-14)
    def rough(f,c):
        return min(1,max(.04,.09+.42*f+.16*f*c))
    values = [rough(f,c) for f,c in product((0,1),(-1.5,1.5))]
    assert isclose((max(values)-min(values))**2,float(RANGE2['roughness']),rel_tol=1e-14)
    assert F(2,5)**2>F(4,27)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    n = check_matrices()
    check_network()
    check_range()
    print(n,'matrices, signed paths, input scale and range controls passed')
