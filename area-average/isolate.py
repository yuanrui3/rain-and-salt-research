"""Exact univariate isolation on [0,1], coefficients in ascending order."""
from fractions import Fraction as F
from math import comb


def poly(seq):
    p = list(map(F, seq))
    while p and not p[-1]:
        p.pop()
    return tuple(p)


def value(p, x):
    out = F(0)
    for c in reversed(p):
        out = out*x+c
    return out


def sign(x):
    return int(x > 0)-int(x < 0)


def derivative(p):
    return poly(i*v for i,v in enumerate(p) if i)


def divide(p, q):
    if not q:
        raise ZeroDivisionError()
    a = list(p)
    out = [F(0)]*max(0, len(p)-len(q)+1)
    for j in reversed(range(len(out))):
        out[j] = a[j+len(q)-1]/q[-1]
        for i,v in enumerate(q):
            a[i+j] -= out[j]*v
    return poly(out),poly(a)


def sequence(p):
    chain = [p]
    q = derivative(p)
    while q:
        remainder = divide(chain[-1], q)[1]
        chain.append(q)
        q = tuple(-v for v in remainder)
    return chain


def layers(p):
    """Each level counts a root once if it survives another derivative GCD."""
    while len(p)>1:
        g = sequence(p)[-1]
        simple, rest = divide(p,g)
        assert not rest
        seq = sequence(simple)
        assert len(seq[-1]) == 1
        yield seq
        p = g


def changes(values):
    s = [sign(x) for x in values if x]
    return sum(a!=b for a,b in zip(s,s[1:]))


def inside(seq,a,b):
    # For square-free input, the Sturm count is for (a,b].
    def at(x):
        return changes(value(p,x) for p in seq)
    return at(a)-at(b)-int(value(seq[0],b)==0)


def bernstein(p,a,b):
    """Bernstein coefficients on [a,b] via the translated power series."""
    n = len(p)-1
    power = [(b-a)**i * sum(comb(j,i)*p[j]*a**(j-i) for j in range(i,n+1))
             for i in range(n+1)]
    return [sum(power[j]*comb(k,j)/comb(n,j) for j in range(k+1))
            for k in range(n+1)]


def certify_gap(p,a,b,want):
    """Nonnegative Bernstein weights give a separate strict interior sign test."""
    pending = [(a,b)]
    while pending:
        x,y = pending.pop()
        coeff = bernstein(p,x,y)
        if all(want*z>=0 for z in coeff) and any(coeff):
            continue
        mid = (x+y)/2
        assert sign(value(p,mid)) == want
        pending.extend([(x,mid),(mid,y)])


def isolate(coeff, bits=24):
    p = poly(coeff)
    if not p:
        return (), (0,)
    levels = list(layers(p))
    zero, one = F(0), F(1)
    found = []
    if levels:
        seq = levels[0]
        for x in (zero,one):
            if not value(p,x):
                found.append((x,x))
        stack = [(zero,one)]
        while stack:
            a,b = stack.pop()
            count = inside(seq,a,b)
            assert count>=0
            if not count:
                continue
            if (count==1 and b-a<=F(1,2**bits) and a>0 and b<1
                    and value(p,a) and value(p,b)
                    and changes(bernstein(seq[0],a,b))==1):
                found.append((a,b))
                continue
            m = (a+b)/2
            if not value(p,m):
                found.append((m,m))
            stack.extend([(a,m),(m,b)])
    # Adjacent boxes can meet at a non-root. Refine until strictly separated.
    found.sort()
    if any(x[1]>=y[0] for x,y in zip(found,found[1:])):
        return isolate(p,bits+4)
    roots, signs = [], []
    left = zero
    for a,b in found+[(one,one)]:
        if a>left:
            direction = sign(value(p,(a+left)/2))
            assert direction
            certify_gap(p,left,a,direction)
            signs.append(direction)
        if (a,b) in found and (not roots or roots[-1][0]!=a):
            if a==b:
                multiplicity = sum(not value(s[0],a) for s in levels)
                q = p
                for _ in range(multiplicity):
                    assert not value(q,a)
                    q = derivative(q)
                assert value(q,a)
            else:
                multiplicity = sum(inside(s,a,b) for s in levels)
                assert sign(value(p,a)*value(p,b)) == (-1)**multiplicity
            roots.append((a,b,multiplicity))
        left = b
    return tuple(roots),tuple(signs)
