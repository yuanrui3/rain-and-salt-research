"""Subdivide uncertain cells without changing either registration law."""
from fractions import Fraction as F
from itertools import product
from contextlib import redirect_stdout
from io import StringIO
import cov_flow as flow


def setup():
    saved = []
    with redirect_stdout(StringIO()):
        flow.report(lambda *v:saved.append(v))
    fields,m,cols,trials,moments,w,relaxed = saved[-1]
    assert m==128 and w==F(44325771,51913475)
    assert moments==[121403264,-709212336]
    (a,d,_),(b,e,_) = trials
    assert d==e==0 and all(not mask.sum(axis=k).any() for mask in (a,b) for k in (0,1))
    return fields,list(map(int,cols)),a,b,w,relaxed


def corners(f,i,j):
    def at(u,v):
        s,t = (1 if u>=0 else -1),(1 if v>=0 else -1)
        x,y = abs(u),abs(v)
        return -sum(f[r,h]*p*q for r,p in [(0,128-x),(s,x)]
                    for h,q in [(0,128-y),(t,y)])
    return tuple(at(i-128+x,j-128+y) for x,y in product(range(2),repeat=2))


def quarters(box):
    a,b,c,d = box
    mid = a+b+c+d
    l,r,u,v = 2*(a+b),2*(c+d),2*(a+c),2*(b+d)
    return ((4*a,l,u,mid),(l,4*b,mid,v),(u,mid,4*c,r),(mid,v,r,4*d))


def visit(boxes,depth,out):
    if any(max(b)<=0 for b in boxes):
        return
    if all(min(b)>=0 for b in boxes):
        for d in range(depth,7):
            out[d][0] += 4**(d-depth)
            out[d][1] += 4**(d-depth)
        return
    out[depth][1] += 1
    if depth<6:
        for child in zip(*(quarters(b) for b in boxes)):
            visit(child,depth+1,out)


def bounds(data):
    fields,cols,a,b,w,relaxed = data
    low,high = flow.envelopes(fields,128,-1)
    base = 0
    totals = [[F(0)]*6 for _ in range(7)]
    released = 0
    for i,j in product(range(256),repeat=2):
        c = cols[j]
        if low[i][j]==high[i][j]:
            if low[i][j]!=c:
                assert a[i,j]==b[i,j]==1-2*c
                base += 1
            continue
        if not relaxed[i,j]:
            released += 1
        coeff = (1-2*c)*(w*int(a[i,j])+(1-w)*int(b[i,j]))
        assert coeff==1 or not relaxed[i,j]
        out = [[0,0] for _ in range(7)]
        visit([corners(f,i,j) for f in fields],0,out)
        for d,(l,h) in enumerate(out):
            if c:
                l,h = 4**d-h,4**d-l
            for k,v in enumerate((1,coeff,1-coeff)):
                totals[d][2*k] += min(l*v,h*v)
                totals[d][2*k+1] += max(l*v,h*v)
    assert released==5
    return [tuple(F(v+(base*4**d if k<4 else 0),65536*4**d) for k,v in enumerate(row))
            for d,row in enumerate(totals)]


def report(check=None):
    data = setup()
    rows = bounds(data)
    if check:
        check(data,rows)
    for d,row in enumerate(rows):
        print(d,*row)
    print('threshold',F(1,10)/rows[-1][1],F(1,10)/rows[-1][2])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
