"""Exact algebra and counterexamples without weather inputs."""
from fractions import Fraction as F
from itertools import product
from chord import classify, label


def rank(x,y):
    a = [[F(1,1+z*b) for b in y] for z in x]
    n = 0
    for k in range(len(y)):
        h = next((j for j in range(n,len(x)) if a[j][k]),None)
        if h is None:
            continue
        a[h],a[n] = a[n],a[h]
        for j in range(n+1,len(x)):
            t = a[j][k]/a[n][k]
            a[j] = [s-t*u for s,u in zip(a[j],a[n])]
        n += 1
    return n


def check():
    import numpy as np
    from chord_score import check_formula
    cases = np.linspace(0,1,128).reshape(32,2,2)
    assert min(check_formula(cases)) >= 5
    for k in range(1,7):
        assert rank(range(6),range(2,k+2)) == k
    assert rank(range(5),range(2,8)) == 5
    assert rank([0,1,2,3,4,4],range(2,8)) == 5
    assert rank(range(6),[2,3,4,5,6,6]) == 5
    for k in range(1,6):
        a,b,c,d = classify(product(range(k),repeat=4))
        assert (a,b,c)==(k*k,k*(k-1),k*(k-1))
        assert a+b+c+d == k**4
    assert label(0,.25,.5,.75)=='unattainable'
    assert label(.25,.75,.75,.25)=='reversed'
    print('PASS Cauchy ranks, repeated poles, five-site test and 979 endpoint quadruples')


if __name__=='__main__':
    check()
