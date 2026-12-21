"""Independent scalar reconstruction of the grid sum at a chosen sample."""
from fractions import Fraction as F
from math import cos, sin, pi
from angle_box import S, polar
from integer_grid import H, R, C, M, axes, rounded
from horizon import terms
from math import fsum


def sample(model, index, n=64, m=M):
    _,_,rows = model
    axis = list(axes(n))[index]
    total = 0
    for site, weights in rows:
        v = tuple(rounded(t,H) for t in site)
        b = tuple(rounded(t,R) for t in weights)
        def product(x,y):
            return sum(s*t for s,t in zip(x,y,strict=True))
        q = F(product(v,axis)*m,H*H)
        bucket = min(m,max(-m,(q+F(1,2))//1))
        sine, angle = polar(bucket*(S//m))
        total += rounded(sine,C)*(product(b,axis)//H) - rounded(angle,C)*(product(b,v)//H)
    return F(total,R*C)


def verify(pairs, model, record, n=64, m=M):
    lo,hi,index,guard,margin = record
    a,b = model[0]
    exact = sample(model,index,n,m)
    assert lo == F(a,S)+exact-guard and hi == F(b,S)+exact+guard+margin
    i,j = divmod(index-1,4*n) if index else (-1,0)
    t,p = (i+1)*pi/(2*n), j*pi/(2*n)
    axis = (sin(t)*cos(p), sin(t)*sin(p), cos(t))
    score = fsum(fsum(terms(*x,axis))-fsum(terms(*y,axis)) for x,y in pairs)/len(pairs)
    if guard:
        assert lo <= F(score) <= hi-margin
    else:
        assert abs(float(lo)-score) < 1e-13
    return score
