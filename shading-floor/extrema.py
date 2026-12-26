"""Channel-specific bounds from ordered transitions and registered fields."""
from functools import lru_cache
from math import dist
import numpy as np
from floor_bound import distances,floor

TOL = 1e-12


def strongest(fields,steps,support):
    """Return half-distance and reachable maxima with their own first witnesses."""
    names = sorted(fields)
    index = {key:i for i,key in enumerate(names)}
    values = np.asarray([fields[key] for key in names])
    matrix = distances(values)
    allowed = [tuple(sorted(index[x] for x in row)) for row in support]
    coordinates = values.tolist()

    @lru_cache(None)
    def separate(i,j):
        return max(dist(x,y) for x,y in zip(coordinates[i],coordinates[j],strict=True))

    @lru_cache(None)
    def evaluate(a,b,labels):
        half,lower,center = floor(matrix,a,b,labels)
        # Independent scalar arithmetic over all candidate fields.
        other = min(max(separate(a,j),separate(b,j)) for j in labels)
        assert abs(half-separate(a,b)/2)<=TOL and abs(lower-other)<=TOL
        assert abs(max(separate(a,center),separate(b,center))-lower)<=TOL
        return half,lower,names[center]

    best = [None,None]
    for i,changes in enumerate(steps):
        for k,x,y in sorted(changes):
            labels = allowed[k]
            half,lower,code = evaluate(index[x],index[y],labels)
            for channel,value in enumerate((half,lower)):
                if best[channel] is None or value>best[channel][0]:
                    best[channel] = value,i,k,x,y,code,len(labels)
    if None in best:
        raise ValueError('Need a changing forecast')
    evaluate.cache_clear()
    separate.cache_clear()
    return tuple(best)


def actual(fields,segments):
    """Find the first maximizing segment, timestamp and site in sweep order."""
    cache = {}
    best = None
    for ordinal,changes in segments:
        for k,(a,b) in sorted(changes.items()):
            if (a,b) not in cache:
                ds = np.linalg.norm(fields[a]-fields[b],axis=1)
                site = int(ds.argmax())
                cache[a,b] = float(ds[site]),site
            value,site = cache[a,b]
            if best is None or value>best[0]:
                best = value,ordinal,k,site,a,b
    if best is None:
        raise ValueError('No differing symbols')
    return best


def decide(half,lower,upper):
    if not all(np.isfinite(x) and x>=0 for x in (half,lower,upper)):
        raise ValueError('Invalid magnitude')
    if lower<half-TOL or upper<lower-TOL:
        raise ArithmeticError('Conflicting bounds')
    return 'Agreement' if abs(upper-lower)<=TOL else 'Unresolved'
