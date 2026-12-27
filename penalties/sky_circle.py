"""Exact angular sign tests for simultaneous and separately scored lamps."""
from fractions import Fraction as F
from math import comb
import transfer_sky as sky

T = F(1,20)


def arc(k):
    # Coefficients in increasing powers of u, with common denominator 1+u^2.
    x,y = (3,0,-3),(0,6,0)
    for _ in range(k):
        x,y = tuple(-v for v in y),x
    return x,y,(4,0,4)


def quadratic(matrix,direction):
    coeff = [F(0)]*5
    for i,x in enumerate(direction):
        for j,y in enumerate(direction):
            for a,u in enumerate(x):
                for b,v in enumerate(y):
                    coeff[a+b] += matrix[i][j]*u*v
    return coeff


def curves(matrix,k):
    tilted = arc(k)
    vertical = ((0,0,0),(0,0,0),(5,0,5))
    def mix(a,b):
        return [(1-T)*x+T*y for x,y in zip(a,b,strict=True)]
    combined = [mix(x,y) for x,y in zip(vertical,tilted,strict=True)]
    return quadratic(matrix,combined),mix(quadratic(matrix,vertical),quadratic(matrix,tilted))


def bernstein(power):
    return [sum(power[j]*F(comb(i,j),comb(4,j)) for j in range(i+1)) for i in range(5)]


def divide(b):
    levels = [b]
    while len(levels[-1])>1:
        row = levels[-1]
        levels.append([(x+y)/2 for x,y in zip(row,row[1:])])
    return [r[0] for r in levels],[r[-1] for r in reversed(levels)]


def leaves(b,left=F(0),right=F(1),depth=0):
    sign = 'H' if min(b)>0 else 'L' if max(b)<0 else '?'
    if sign!='?' or depth==12:
        yield left,right,sign,min(b),max(b),depth
        return
    a,c = divide(b)
    mid = (left+right)/2
    yield from leaves(a,left,mid,depth+1)
    yield from leaves(c,mid,right,depth+1)


def front(field):
    for row in field.reshape(-1,3):
        ratios = [float(v).as_integer_ratio() for v in row]
        den = max(q for _,q in ratios)
        x,y,z = (n*(den//d) for n,d in ratios)
        assert z>0 and 16*z*z>9*(x*x+y*y)


def matrices():
    for mode,kind,tag,_,fields,w,_ in sky.cases():
        if tag!='E':
            continue
        if kind=='uniform':
            for x in fields:
                front(x)
        a,b = [sky.moments(x,[w])[0] for x in fields]
        matrix = [[b[i][j]-a[i][j] for j in range(3)] for i in range(3)]
        yield mode,kind,matrix,fields,w


def summary(matrix,j):
    pieces = [curves(matrix,k)[j] for k in range(4)]
    assert all(sum(p)==4*pieces[(k+1)%4][0] for k,p in enumerate(pieces))
    rows = [(k,*v) for k,p in enumerate(pieces) for v in leaves(bernstein(p))]
    counts = [sum(r[3]==s for r in rows) for s in ('H','L','?')]
    return counts,max(r[-1] for r in rows),rows


def report():
    for mode,kind,matrix,_,_ in matrices():
        for j,name in enumerate(('simultaneous','separate')):
            counts,depth,rows = summary(matrix,j)
            print(mode,kind,name,*counts,depth)
            for k,l,r,sign,*_ in rows:
                if sign=='?' or (counts[0] and counts[1]):
                    print(k,l,r,sign)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
