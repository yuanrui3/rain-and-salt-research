"""A checked int64 grid evaluator with an explicit absolute error budget."""
from functools import lru_cache
from fractions import Fraction as F
import numpy as np
from angle_box import S, PI, polar, quarter, times

H, R, C, M = 2**25, 2**42, 2**22, 2**15


def rounded(interval, units):
    a,b = interval
    v = ((a+b)*units + S)//(2*S)
    assert a <= b and max(abs(v*S-a*units),abs(v*S-b*units)) <= S
    return v


@lru_cache(maxsize=2)
def values(m):
    assert m > 0 and S%m == 0 and m <= M
    entries = []
    for i in range(-m,m+1):
        s,t = polar(i*(S//m))
        x,y = rounded(s,C),rounded(t,C)
        assert 0 <= x <= C and 0 <= y <= 4*C
        entries.append((x,y))
    return np.array(entries,dtype=np.int64).T.copy()


def axes(n):
    quarter_circle = [quarter(i,n) for i in range(n+1)]
    for i,(z,r) in enumerate(quarter_circle):
        for j in range(4*n if i else 1):
            u,v = quarter_circle[j%n]
            a,b = rounded(times(r,u),H),rounded(times(r,v),H)
            for _ in range(j//n):
                a,b = -b,a
            yield a,b,rounded(z,H)


def bounds(size,count,n,m):
    b = F(size,S)
    err_cos = F(5,H)+F(1,2*m)
    magnitude = b+F(2*count,R)
    guard = F(20*count,R) + magnitude*(3*err_cos + F(12,H) + F(5,C))
    interpolation = F(5,8)*b*F(PI[1],2*S*n)**2
    return guard,interpolation


def enclose(model,n=64,m=M):
    constant,size,rows = model
    units = list(axes(n))
    assert len(units)==4*n*n+1
    if not rows:
        return F(constant[0],S), F(constant[1],S), 0, F(0), F(0)
    ns = [[rounded(t,H) for t in normal] for normal,b in rows]
    bs = [[rounded(t,R) for t in b] for normal,b in rows]
    # Prove no int64 kernel operation can overflow before casting.
    mass = sum(abs(v) for row in bs for v in row)
    assert max(abs(v) for row in units+ns for v in row) <= H
    assert H*mass < 2**63 and 5*C*(mass+len(rows)) < 2**63
    assert 4*H*H < 2**63 and H*H%(2*m)==0
    normals = np.array(ns,dtype=np.int64)
    coeff = np.array(bs,dtype=np.int64)
    along = (normals*coeff).sum(axis=1)//H
    sine, beta = values(m)
    width = H*H//m
    best, position = None, None
    for i in range(0,len(units),128):
        grid = np.array(units[i:i+128],dtype=np.int64)
        index = np.clip((grid @ normals.T + width//2)//width,-m,m)+m
        tangent = (grid @ coeff.T)//H
        sums = (sine[index]*tangent-beta[index]*along).sum(axis=1)
        j = int(sums.argmax())
        if best is None or int(sums[j]) > best:
            best,position = int(sums[j]),i+j
    guard,interpolation = bounds(size,len(rows),n,m)
    centre = F(best,R*C)
    low = F(constant[0],S)+centre-guard
    high = F(constant[1],S)+centre+guard+interpolation
    return low,high,position,guard,interpolation
