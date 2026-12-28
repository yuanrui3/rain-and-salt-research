"""Bound the pooled drift ordering under changes to adjacent slopes."""
from fractions import Fraction as F
from hashlib import sha256
from drift_order_form import matrix
from drift_order_pairs import HERE, get_fields

PLAN = '8d65899bd6b30822c4b1b5518eb03e36dc2e7778ede6135a5325f71c73158699'
GRID = 10000


def increments(arms):
    keys, form = matrix(list(zip(*arms, strict=True)))
    den = max(g.as_integer_ratio()[1] for g, x in keys)
    # A key of byte x includes increments 1 through x. Accumulate
    # signed rectangles by their far corner and take suffix sums.
    a = [[0]*256 for _ in range(256)]
    for (i,j), coeff in form.items():
        g,x = keys[i]
        h,y = keys[j]
        a[x][y] += coeff * int(F(g)*den) * int(F(h)*den)
    for i in range(255,0,-1):
        for j in range(255,0,-1):
            a[i][j-1] += a[i][j]
    for i in range(255,0,-1):
        for j in range(1,256):
            a[i-1][j] += a[i][j]
    return [row[1:] for row in a[1:]], (510*den)**2


def constants(a):
    h = list(map(sum,a))
    order = sorted(range(len(h)),key=h.__getitem__)
    mid = len(h)//2
    assert len(h)==2*mid+1
    m = h[order[mid]]
    d = [0]*len(h)
    for i,j in zip(order[:mid],order[mid+1:],strict=True):
        d[i],d[j] = 1,-1
    c = sum(h)
    l = 2*sum(abs(x-m) for x in h)
    b = sum(sum(map(abs,row)) for row in a)
    q = sum(d[i]*v*d[j] for i,row in enumerate(a) for j,v in enumerate(row))
    assert c>0 and 2*sum(x*y for x,y in zip(h,d,strict=True))==-l
    return c,l,b,q,d


def bounds(c,l,b,q):
    safe, first = None, None
    for k in range(GRID):
        base = GRID*(GRID*c-k*l)
        if base-k*k*b>0:
            safe = k
        if base+k*k*q<0 and first is None:
            first = k
    return safe,first


def main():
    assert __debug__ and sha256((HERE/'DriftOrderSlopePlan.md').read_bytes()).hexdigest()==PLAN
    a,scale = increments(get_fields(True)[2])
    c,l,b,q,d = constants(a)
    safe,first = bounds(c,l,b,q)
    print('ramp',format(float(F(c,scale)),'.10e'))
    print('linear',format(float(F(l,c)),'.8f'),'quadratic',format(float(F(b,c)),'.8f'))
    print('grid',GRID,'safe',safe,'negative',first)


if __name__=='__main__':
    main()
