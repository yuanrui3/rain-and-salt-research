"""Universal recovery of pooled action loss under arbitrary symbol reuse."""
from fractions import Fraction as Q
from itertools import combinations
from collections import defaultdict


def inputs(records):
    rows = []
    for weight,labels in records:
        if type(weight) not in (int,Q) or weight<=0 or len(labels)!=4:
            raise ValueError('Positive rational weight and four symbols required')
        rows.append((Q(weight),tuple(labels)))
    if not rows:
        raise ValueError('Empty population')
    return rows


def criterion(records):
    # Accumulate coefficients for singletons and within-record doubletons.
    # Each coefficient pair represents interaction and action respectively.
    terms = defaultdict(lambda:[Q(0),Q(0)])
    for w,row in inputs(records):
        def value(group):
            a,b,c,d = (int(k in group) for k in row)
            return w*((b-a)-(d-c))**2,w*Q((b-a)**2+(d-c)**2,2)
        unit = {k:value({k}) for k in dict.fromkeys(row)}
        for k,(i,a) in unit.items():
            total = terms[frozenset([k])]
            total[0] += i
            total[1] += a
        for k,l in combinations(unit,2):
            pair = frozenset([k,l])
            for j,x in enumerate(value(pair)):
                terms[pair][j] += x-unit[k][j]-unit[l][j]
    first = None
    for group,(i,a) in terms.items():
        if len(group)==2:
            for k in group:
                x,y = terms[frozenset([k])]
                i,a = i+x,a+y
        if i==0:
            if a:
                return None,(group,frozenset())
            continue
        if first is None:
            first = a/i,group
        elif a/i!=first[0]:
            return None,(first[1],group)
    return (first[0] if first else Q(0)),None


def witness(records):
    rows = inputs(records)
    ratio,probes = criterion(rows)
    if ratio is not None:
        raise ValueError('Action score already determined')
    keys = tuple(dict.fromkeys(k for _,r in rows for k in r))
    p,q = ({k:Q(int(k in g)) for k in keys} for g in probes)
    weight = sum(w for w,r in rows)
    def combine(x,y,factor=1):
        return {k:x[k]+factor*y[k] for k in keys}
    def product(x,y):
        def responses(r,f):
            a,b,c,d = map(f.get,r)
            return b-a,d-c
        i,a = Q(0),Q(0)
        for w,r in rows:
            u,v = responses(r,x)
            s,t = responses(r,y)
            i += w*(u-v)*(s-t)
            a += w*(u*s+v*t)/2
        return i,a
    ip = product(p,p)[0]
    if ip:
        z = combine(q,p,-product(p,q)[0]/ip)
        if product(p,z)[1]:
            u,v = p,z
        else:
            u = combine(p,z)
            iz = product(z,z)[0]
            v = {k:ip*z[k]-iz*p[k] for k in keys}
        p,q = combine(u,v),combine(u,v,-1)
    assert product(p,p)[0]==product(q,q)[0] and product(p,p)[1]!=product(q,q)[1]
    def mean(f):
        return sum(w*sum(f[k] for k in r) for w,r in rows)/(4*weight)
    def centre(f):
        mu = mean(f)
        return {k:v-mu for k,v in f.items()}
    p,q = centre(p),centre(q)
    gap = mean({k:q[k]**2-p[k]**2 for k in keys})
    p = {k:v+(1+gap)/2 for k,v in p.items()}
    q = {k:v+(1-gap)/2 for k,v in q.items()}
    scale = 1+max(abs(v) for f in (p,q) for v in f.values())
    return tuple({k:v/scale for k,v in f.items()} for f in (p,q))
