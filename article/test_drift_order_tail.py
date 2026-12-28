"""Verify the published upper bounds with integer Taylor intervals."""
from fractions import Fraction as F
from itertools import product
from drift_order_tail import (get_fields,model,HERE,groups,components,upper,GRID,
                              moments,tables,SCALE)

Q = 1<<384


def ceil(a,b):
    return -(-a//b)


def exponential(x):
    # Bound exp(x) at positive x. For the reduced argument <=1,
    # the remaining tail after 100 terms is below 2/101! < 1/Q.
    assert x>=0
    count = 0
    while x>1:
        count += 1
        x /= 2
    lo = hi = a = b = Q
    for i in range(1,101):
        a = a*x.numerator//(i*x.denominator)
        b = ceil(b*x.numerator,i*x.denominator)
        lo += a
        hi += b
    hi += 1
    for _ in range(count):
        lo,hi = lo*lo//Q,ceil(hi*hi,Q)
    return lo,hi


def bracket(parts,k):
    t = F(2)**k
    m = sum(e for e,v,l in parts)
    lo,hi = exponential(t*m)
    a = b = Q
    for e,v,l in parts:
        if not v:
            continue
        u = e-l
        lower,higher = exponential(t*u)
        dl = (lower-Q-t*u*Q)*v/(u*u)
        dh = (higher-Q-t*u*Q)*v/(u*u)
        a = a*(Q+dl.__floor__())//Q
        b = ceil(b*(Q+dh.__ceil__()),Q)
    return min(F(1),F(a,hi)),min(F(1),F(b,lo))


toy = [(-3,1,2),(1,1,2),(-1,4,4)]
parts = []
for xs in toy:
    m = F(sum(xs),len(xs))
    parts.append((m,sum((x-m)**2 for x in xs)/len(xs),min(xs)))
choices = list(product(*toy))
risk = F(sum(sum(row)<=0 for row in choices),len(choices))
for k in (-4,-1,0):
    lo,hi = bracket(parts,k)
    bound = F(upper(parts,k))
    assert risk<=lo<=hi<=bound<=hi+F(1,10**50)
fields,_,arms = get_fields(True)
table,rows,g = model(fields,arms)
parts = []
blocks = list(components(g))
assert len(blocks)==18 and sum(map(len,blocks))==len(g)
seen = set()
for block in blocks:
    ids = set().union(*(set(ij) for ij in block))
    assert not ids.intersection(seen)
    seen.update(ids)
for j in range(16):
    values = [tuple(map(float,t[j,:3])) for t in table]
    opts,p,*_ = tables(values)
    per_site = list(groups(values,g))
    m,v,_ = moments(g,opts,p)
    assert (m,v)==tuple(map(sum,zip(*per_site,strict=True)))[:2]
    parts.extend(per_site)
assert len(parts)==288 and all(v>0 for m,v,l in parts)
report = (HERE/'drift-order-tail.txt').read_text().splitlines()
assert report[0]=='groups 288 constant 0'
results = {}
for k,line in zip(GRID,report[1:-1],strict=True):
    exponent,x = line.split()
    assert int(exponent)==k
    lo,hi = bracket(parts,k)
    value = F(upper(parts,k))
    assert 0<lo<=hi<=value<=F(x)<=1
    assert F(x)/lo<=1+F(1,10**11)
    results[k] = F(x)
best = min(results,key=results.get)
assert best==-22 and results[best]==F('2.024086103045e-45')
assert report[-1].split()[1:3]==['-22','2.024086103045e-45']
assert report[-1].split()[-1]==(HERE/'drift-order-half.txt').read_text().split()[-1]
