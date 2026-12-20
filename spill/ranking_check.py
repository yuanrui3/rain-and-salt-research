"""Direct response checks, without access to storm records."""
from fractions import Fraction as F
from math import sqrt

from ranking import LO, MONO, HI, classify, extremes, features, moments, realize, value
from test_ranking import independent, interpolate


def direct(rows,a,b):
    total = 0
    for signal,mask in rows:
        y = [F(9,100)+w*t*(a+(b-a)*t) for t,w in zip(signal,mask,strict=True)]
        total += ((y[2]-y[0])-(y[3]-y[1]))**2
    return total/len(rows)


def exact_rows(data):
    rows = []
    for f,m in data:
        pair = tuple(map(F,f)),tuple(map(F,m))
        assert all(0<=v<=1 for row in pair for v in row)
        assert pair[1][:2]==pair[1][2:]
        rows.append(pair)
    return rows


def polynomial(rows):
    p = moments([features(f,m) for f,m in rows])
    checks = []
    for k in (MONO,F(0),F(1)):
        a,b = realize(k)
        checks.append(direct(rows,a,b)/(a*a))
    assert interpolate(*checks)==p
    assert direct(rows,F('.42'),F('.42'))==F('.42')**2*p[0]
    return p


def comparison(left,right):
    assert len(left)==len(right)>0
    assert all(u[1]==v[1] for u,v in zip(left,right,strict=True))
    l,r = polynomial(left),polynomial(right)
    q = tuple(y-x for x,y in zip(l,r,strict=True))
    output = {}
    for lower in (MONO,LO):
        ends = extremes(q,lower)
        label = classify(ends[0][0],ends[1][0])
        assert independent(q,lower)==label
        evidence = []
        for gap,k in ends:
            a,b = realize(k)
            assert F('.18')<=a<=F('.66') and F('.18')<=b<=F('.66')
            if lower==MONO:
                assert 2*b>=a
            x,y = direct(left,a,b),direct(right,a,b)
            assert x==a*a*value(l,k) and y==a*a*value(r,k)
            assert y-x==a*a*gap
            evidence.append((gap,k,sqrt(x),sqrt(y)))
        output[lower] = label,evidence
    return q,output


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    from itertools import product
    data = exact_rows((f,(1,F(1,2),1,F(1,2))) for f in product((0,F(1,3),1),repeat=4))
    assert comparison(data,data)[0]==(0,0,0)
    for i in range(0,72,9):
        x,y = data[i:i+9],data[i+9:i+18]
        p,results = comparison(x,y)
        rev,reversed_results = comparison(y,x)
        assert p==tuple(-v for v in rev)
        for low in (MONO,LO):
            for j in range(2):
                one = results[low][1][j]
                two = reversed_results[low][1][1-j]
                assert one==(-two[0],two[1],two[3],two[2])
    print('Invented direct interactions, interpolation, scales and arm swaps passed')
