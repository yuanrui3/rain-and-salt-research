"""Sharp order and constant bounds for a one-dimensional angular sweep."""
from fractions import Fraction as F
from itertools import combinations


def values(rows):
    phi = [p for p,_ in rows]
    if (len(rows)<2 or phi!=sorted(set(phi)) or
            any(type(p)!=int or p<0 or p>180 for p in phi)):
        raise ValueError('azimuths')
    y = [F(v) for _,v in rows]
    if min(y)<=0:
        raise ValueError('positive BRF required')
    return phi,y


def score(rows,order,relative):
    phi,y = values(rows)
    if order not in ('increasing','decreasing','constant'):
        raise ValueError(order)
    best = F()
    where = []
    for i,j in combinations(range(len(y)),2):
        a,b = y[i],y[j]
        diff = {'increasing':a-b,'decreasing':b-a,'constant':abs(a-b)}[order]
        loss = diff/(a+b if relative else 2)
        if loss>best:
            best = loss
            where = []
        if loss==best and best>0:
            where.append((phi[i],phi[j]))
    return best,where


def fit(rows,order,relative,radius):
    """Return a feasible sequence in original order, or None if no such fit."""
    _,y = values(rows)
    if radius<0:
        raise ValueError('radius')
    lower,upper = zip(*[(v-d,v+d) for v in y
                        for d in (v*radius if relative else radius,)])
    if order=='constant':
        trial = [max(lower)]*len(y)
    elif order=='increasing':
        trial = [max(lower[:j+1]) for j in range(len(y))]
    elif order=='decreasing':
        trial = [max(lower[j:]) for j in range(len(y))]
    else:
        raise ValueError(order)
    if any(w>u for w,u in zip(trial,upper)):
        return None
    return trial
