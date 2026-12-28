"""Independent high-precision row check and explicit signed perturbations."""
from decimal import Decimal as D, getcontext, ROUND_CEILING
from itertools import product
from fractions import Fraction as F
from collections import Counter
from drift_order_error import get_fields, model, HERE, U, ERROR, enclose, coefficients

getcontext().prec = 80


def norm(v):
    return sum(x*x for x in v).sqrt()


def diff(a,b):
    return [x-y for x,y in zip(a,b,strict=True)]


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def ceilnorm(v):
    return int(norm(v).to_integral_value(rounding=ROUND_CEILING))


def contrast(y):
    result = D(0)
    for sign,(a,b,c,d) in rows:
        delta = diff(diff(y[c],y[a]),diff(y[d],y[b]))
        result += sign*dot(delta,delta)
    return result


fields,_,arms = get_fields(True)
table,rows,_ = model(fields,arms)
matrix = Counter()
for s,row in rows:
    for i,w in zip(row,(-1,1,1,-1),strict=True):
        for j,v in zip(row,(-1,1,1,-1),strict=True):
            matrix[i,j] += s*w*v
keys = {i for (i,j),v in matrix.items() if v}
h = {i:{j:matrix[i,j] for j in keys if matrix[i,j]} for i in keys}
assert all(sum(row.values())==0 for row in h.values())
totals = [0,0,0]
margin = int((HERE/'drift-order-unit.txt').read_text().splitlines()[2].split()[0])-ERROR
for site in range(16):
    raw = [tuple(map(float,t[site,:3])) for t in table]
    centers,radii,opts,ref = {},{},{},{}
    for i,v in enumerate(raw):
        bins = [enclose(x) for x in v]
        def normalized(y):
            d = norm(list(map(D,y)))
            return [D(x)/d for x in y]
        def floorvec(y):
            return [D(int((x*U).__floor__())) for x in y]
        ref[i] = normalized([t[1] for t in bins])
        if i in keys:
            centers[i] = floorvec(ref[i])
            opts[i] = [floorvec(normalized(z)) for z in product(*[(t[0],t[2]) for t in bins])]
            radii[i] = 2+max(ceilnorm(diff(centers[i],p)) for p in opts[i])
    linear = radial = quad = 0
    for i,neighbors in h.items():
        center = [sum(w*centers[j][c] for j,w in neighbors.items()) for c in range(3)]
        linear += ceilnorm(center)+sum(abs(w)*radii[j] for j,w in neighbors.items())
        lo = hi = 0
        for j,w in neighbors.items():
            quad += abs(w)
            if i!=j:
                variants = [w*x*x for a in opts[i] for b in opts[j]
                            for d in [ceilnorm(diff(a,b))] for x in (max(0,d-5),d+4)]
                lo += min(variants)
                hi += max(variants)
        radial += max(abs(lo),abs(hi))
    terms = [2*U*linear,radial,U*U*quad]
    assert terms==list(coefficients(raw,h))
    totals = [a+b for a,b in zip(totals,terms,strict=True)]
    original = contrast(ref)
    for index in [0,1]:
        for k in [8,11,14,22]:
            eps = D(2)**(-k)
            y = {}
            for i,p in ref.items():
                direction = p if index else [D(c==i%3) for c in range(3)]
                y[i] = [x+(-1)**i*eps*d for x,d in zip(p,direction,strict=True)]
            assert abs(contrast(y)-original)*U**2<=eps*terms[index]+eps**2*terms[-1]
report = (HERE/'drift-order-error.txt').read_text().splitlines()
assert report[0]==f'margin {margin} quadratic {totals[-1]}'
for line,coefficient in zip(report[2:],totals[:2],strict=True):
    name,value,k,*flags = line.split()
    ok = [margin>coefficient*F(1,2**j)+totals[-1]*F(1,4**j) for j in range(41)]
    assert int(value)==coefficient and ok.index(True)==int(k)
    assert list(map(int,flags))==[int(ok[j]) for j in (22,14,11,8)]
