"""Universal optimality of a fixed contrast decision on a finite alphabet."""
from fractions import Fraction as Q


def dot(u,v):
    return sum(x*y for x,y in zip(u,v,strict=True))


def diff(u,v):
    return tuple(x-y for x,y in zip(u,v,strict=True))


def edge(a,b,n):
    if any(type(i)!=int or not 0<=i<n for i in (a,b)):
        raise ValueError('Invalid symbol')
    return tuple(Q(int(i==b)-int(i==a)) for i in range(n))


def rejector(pairs,weights,chosen,n):
    """Return None or a strictly better index and a witnessing scalar lookup."""
    if type(n)!=int or n<1 or type(chosen)!=int or not 0<=chosen<len(pairs):
        raise ValueError('Invalid dimensions')
    if len(weights)!=len(pairs) or any(type(x)!=Q or x<0 for x in weights) or sum(weights)!=1:
        raise ValueError('Expected exact probabilities')
    rows = [edge(a,b,n) for a,b in pairs]
    r = rows[chosen]
    mu = tuple(sum(w*x for w,x in zip(weights,col)) for col in zip(*rows))
    d = diff(mu,r)
    for index,y in enumerate(rows):
        v = diff(y,r)
        a,b,c = dot(v,v),dot(v,d),dot(d,d)
        if not a:
            continue
        det = a*c-b*b
        if det:
            # Solve for dot(v,f) = dot(d,f) = 1.
            f = tuple(((c-b)*x+(a-b)*z)/det for x,z in zip(v,d))
        elif 2*b>a:
            f = v
        else:
            continue
        lo,hi = min(f),max(f)
        return index,tuple((x-lo)/(hi-lo) for x in f)
    return None


def loss(pairs,weights,table,i):
    # Direct replay, deliberately independent of the incidence representation.
    def contrast(pair):
        a,b = pair
        return tuple(y-x for x,y in zip(table[a],table[b],strict=True))
    prediction = contrast(pairs[i])
    return sum(w*sum((x-y)**2 for x,y in zip(prediction,contrast(pair),strict=True))
               for pair,w in zip(pairs,weights,strict=True))


def normals(pairs,weights,f,chosen,alternative):
    """Lift a verified scalar counterexample to exact unit normals."""
    if any(type(x)!=Q or not 0<=x<=1 for x in f):
        raise ValueError('Expected exact normalized lookup')
    if len(weights)!=len(pairs) or any(type(x)!=Q or x<0 for x in weights) or sum(weights)!=1:
        raise ValueError('Expected exact probabilities')
    scalar = [(x,) for x in f]
    if loss(pairs,weights,scalar,chosen)<=loss(pairs,weights,scalar,alternative):
        raise ValueError('No strict improvement')
    t = Q(1)
    while True:
        table = []
        for x in f:
            u = t*x
            table.append((2*u/(1+u*u),Q(0),(1-u*u)/(1+u*u)))
        if loss(pairs,weights,table,chosen)>loss(pairs,weights,table,alternative):
            return table
        t /= 2


def sparse(pairs,weights,chosen):
    """Common optimum test in expected linear dictionary operations.

    Inputs are exact probabilities on attainable pairs of hashable symbols.
    A zero-mass pair can still be selected and must be considered as a rival.
    """
    if type(chosen)!=int or not 0<=chosen<len(pairs):
        raise ValueError('Invalid decision')
    if len(weights)!=len(pairs) or any(type(x)!=Q or x<0 for x in weights) or sum(weights)!=1:
        raise ValueError('Expected exact probabilities')
    mass,balance = {},{}
    def key(pair):
        return None if pair[0]==pair[1] else tuple(pair)
    for pair,w in zip(pairs,weights):
        a,b = pair
        row = key(pair)
        mass[row] = mass.get(row,0)+w
        balance[a] = balance.get(a,0)-w
        balance[b] = balance.get(b,0)+w
    target = key(pairs[chosen])
    if len(mass)<=2:
        return 2*mass[target]>=1
    if target is None and not any(balance.values()):
        return True
    if mass[target]==1:
        return True
    if len(mass)==3 and None in mass:
        u,v = [r for r in mass if r is not None]
        if u==v[::-1]:
            mean = mass[u]-mass[v]
            return abs(mean-{u:1,v:-1,None:0}[target])==min(abs(mean-x) for x in (-1,0,1))
    return False
