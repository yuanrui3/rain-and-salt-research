"""Enclose the constant and collected coefficients of the diffuse error gap."""
from collections import Counter, defaultdict
from math import isqrt
from angle_box import PI, S, ZERO, plus, minus, dot, div, root, bend, ratio, vector, times


def scale(a, k):
    return (k*a[0],k*a[1]) if k>=0 else (k*a[1],k*a[0])


def signed_ratio(a,b):
    if a[0] >= 0:
        return ratio(a,b)
    if a[1] <= 0:
        return scale(ratio(scale(a,-1),b),-1)
    return a[0]*S//b[0], -((-a[1]*S)//b[0])


def collect_exact(pairs):
    """Unrounded normalization and dyadic filter weights, no measured constants."""
    unique, pair_products = {}, Counter()
    coefficients = defaultdict(lambda: [ZERO]*3)
    level = ZERO
    for pair in pairs:
        for sign,(normals,weights) in zip((1,-1),pair,strict=True):
            totals = Counter()
            for n,w in zip(normals,weights,strict=True):
                raw = tuple(map(float,n))
                if raw not in unique:
                    unique[raw] = vector(raw)
                q = int(w*256)
                assert q/256 == w
                totals[raw] += q
            atoms = [(n,k) for n,k in sorted(totals.items()) if k]
            d = [ZERO]*3
            for n,k in atoms:
                for j,t in enumerate(unique[n]):
                    d[j] = plus(d[j],scale(t,k))
            level = plus(level,scale(dot(d,d),sign))
            for i,(n,k) in enumerate(atoms):
                for j,v in enumerate(d):
                    coefficients[n][j] = plus(coefficients[n][j],scale(v,sign*k))
                for m,a in atoms[:i]:
                    pair_products[n,m] += sign*k*a
    offset = times(PI,level)
    for (n,m),v in pair_products.items():
        if v:
            offset = plus(offset,scale(bend(dot(unique[n],unique[m])),v))
    divisor = scale(PI,3*len(pairs)*256**2)
    constant = signed_ratio(offset,divisor)
    rows = []
    magnitude = 0
    for n, v in sorted(coefficients.items()):
        b = tuple(signed_ratio(t,divisor) for t in v)
        upper = sum(max(abs(x),abs(y))**2 for x,y in b)
        if upper:
            magnitude += isqrt(upper)+1
            rows.append((unique[n],b))
    return constant,magnitude,rows
