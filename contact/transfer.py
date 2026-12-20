"""Compare two fitted memory rules with the same analytic target."""
from fractions import Fraction as Q
from functools import lru_cache

import numpy as np
import compare
import continuation as study
import continue_surface as material
from enclose import box
from transfer_bound import margins, interval, decide

N = len(material.POINTS)
ACTIVE = [3*material.POINTS.index(site)+k for site in material.VARY for k in range(3)]
METHODS = ('neural','table')


@lru_cache(1)
def table():
    return compare.trial.fit(*compare.trial.training())


@lru_cache(512)
def films(event,t):
    z = np.empty((2,N))
    for i,(x,y) in enumerate(material.POINTS):
        for s in (0,1):
            intercept,slope = material.affine(x,y,s,event)
            z[s,i] = max(0,intercept+slope*t)
    assert np.all((0 <= z) & (z <= 1))
    return z


@lru_cache(1024)
def fitted(method,event,t):
    off,on = compare.render(films(event,t),method,table())
    response = on[:,:3]-off[:,:3]
    assert np.isfinite(response).all()
    return response.ravel()


@lru_cache(None)
def constant(event,x,y):
    if 4*x*x + 9*y*y > 144:
        return (box(0),)*3
    assert y < 0
    hit,base = [material.branch(x,y,s,event,Q(0),Q(0))[0] for s in (True,False)]
    return study.delta(hit,base)


@lru_cache(512)
def target(event,t):
    active = iter(material.field(event,t,t))
    out = []
    for x,y in material.POINTS:
        if (x,y) in material.VARY:
            out.extend(next(active) for _ in range(3))
        else:
            out.extend(constant(event,x,y))
    assert next(active,None) is None and len(out)==3*N
    return tuple(out)


def projection(event,a,b,v):
    if a == b:
        return 0,0,0
    tiles,lower = study.pieces(event)
    ids = [i for i,(x,y) in enumerate(tiles) if x < b and y > a]
    k = min(lower[i,j] for i in ids for j in ids if i <= j)
    small = tuple(v[i] for i in ACTIVE)
    bounds = [study.dot(small,material.field(event,*tiles[i],True)) for i in ids]
    return k,min(l for l,h in bounds),max(h for l,h in bounds)


def error(event,parts,p):
    a,b = parts[0][0],parts[-1][1]
    u,w = target(event,a),target(event,b)
    predicted = tuple(box(float(x)) for x in p)
    centre = tuple((x+y)/2 for x,y in zip(u,w,strict=True))
    v = study.delta(predicted,centre)
    k,l,h = projection(event,a,b,v)
    extra = margins(b-a,k,l,h,parts == ((a,a),(b,b)))
    bound = interval(u,w,predicted,N,extra)
    shift = study.rms(predicted,centre)
    return bound,extra == 0,shift


def predictions(method,event,parts):
    a,b = parts[0][0],parts[-1][1]
    t = study.control(parts)
    two = (fitted(method,event,a)+fitted(method,event,b))/2
    one = fitted(method,event,t)
    return two,one


@lru_cache(2048)
def result(method,event,parts):
    a,b = parts[0][0],parts[-1][1]
    optimal = study.rms(target(event,a),target(event,b),2)
    two,one = [error(event,parts,p) for p in predictions(method,event,parts)]
    def encode(parts):
        d,exact,v = parts
        return (d.lo,d.hi,int(exact),v.lo,v.hi)
    return (optimal.lo,optimal.hi,*encode(two),*encode(one),decide(two[0],one[0]))


def rows():
    for event in material.EVENTS:
        for method in METHODS:
            for key,parts in study.reports():
                yield (method,event,*key,*result(method,event,parts))


if __name__ == '__main__':
    for row in rows():
        print(*row)
