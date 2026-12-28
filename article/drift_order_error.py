"""Uniform post-normalization error budgets for the pooled sign."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import isqrt
from drift_order_unit import U, ERROR, HERE, get_fields, model, enclose, unit

PLAN = '72f97abfc6fc39fd2e34350501a4c0d35256f8a037e1b675f43aad67797e48b0'


def upper(v):
    n = sum(x*x for x in v)
    return isqrt(n)+int(isqrt(n)**2!=n)


def distance(a,b):
    return upper([x-y for x,y in zip(a,b,strict=True)])


def symmetric(g):
    rows = defaultdict(dict)
    for (i,j),v in g.items():
        if i==j:
            rows[i][i] = v
        else:
            assert v%2==0
            rows[i][j] = rows[j][i] = v//2
    assert all(sum(row.values())==0 for row in rows.values())
    return rows


def coefficients(values,h):
    options,anchor,radius = {},{},{}
    for i in h:
        levels = [enclose(x) for x in values[i]]
        options[i] = [unit(y) for y in product(*(sorted({a,b}) for a,m,b in levels))]
        anchor[i] = unit(tuple(m for a,m,b in levels))
        radius[i] = max(distance(y,anchor[i]) for y in options[i])+2
    arbitrary = radial = quadratic = 0
    for i,row in h.items():
        center = [sum(v*anchor[j][c] for j,v in row.items()) for c in range(3)]
        arbitrary += upper(center)+sum(abs(v)*radius[j] for j,v in row.items())
        # Exact unit-vector dot products reduced to squared differences.
        lo = hi = 0
        for j,v in row.items():
            quadratic += abs(v)
            if i==j:
                continue
            ds = [distance(a,b) for a in options[i] for b in options[j]]
            # Integer ceiling adds at most one. Each vector floor costs <2.
            p,q = max(0,min(ds)-5)**2,(max(ds)+4)**2
            lo += min(v*p,v*q)
            hi += max(v*p,v*q)
        radial += max(abs(lo),abs(hi))
    # All score coefficients in units 1/U² before averaging.
    return 2*U*arbitrary,radial,U*U*quadratic


def budgets(margin,linear,quad):
    def good(k):
        return margin*(1<<(2*k))>linear*(1<<k)+quad
    return next((k for k in range(41) if good(k)),None),*(int(good(k)) for k in (22,14,11,8))


def main():
    assert __debug__ and sha256((HERE/'DriftOrderErrorPlan.md').read_bytes()).hexdigest()==PLAN
    fields,_,arms = get_fields(True)
    table,_,g = model(fields,arms)
    h = symmetric(g)
    source = (HERE/'drift-order-unit.txt').read_text().splitlines()
    margin = int(source[2].split()[0])-ERROR
    assert margin>0
    terms = [coefficients([tuple(map(float,v[j,:3])) for v in table],h) for j in range(16)]
    general,parallel,quad = map(sum,zip(*terms,strict=True))
    print('margin',margin,'quadratic',quad)
    print('class linear k pass22 pass14 pass11 pass8')
    for name,cost in [('arbitrary',general),('parallel',parallel)]:
        print(name,cost,*budgets(margin,cost,quad))


if __name__=='__main__':
    main()
