"""Replay maximizing pairs independently of the path-index differences."""
from fractions import Fraction as Q
from math import dist


def sample(bounds,read):
    result = []
    left = Q(0)
    for a,b in [*bounds,(Q(1),Q(1))]:
        if not left<a<=b<=1:
            raise ArithmeticError('Overlapping or unordered bounds')
        result.append(read((left+a)/2))
        left = b
    return result


def lower_witness(record,cuts,raw_intervals,groups,read,fields,half):
    value,transition,k,a,b,center,count = record
    local = [edge for edge,(_,_,updates) in zip(raw_intervals,groups,strict=True)
             if any(index==k for index,c,j in updates)]
    trace = sample(local,lambda x:read(x,k))
    labels = set(trace)
    assert len(labels)==count and center in labels
    j = local.index(cuts[transition])
    assert (trace[j],trace[j+1])==(a,b)
    def error(x,y):
        return max(dist(v,w) for v,w in zip(fields[x],fields[y],strict=True))
    best = min(max(error(x,a),error(x,b)) for x in labels)
    assert abs(max(error(center,a),error(center,b))-best)<=1e-12
    assert abs(value-(error(a,b)/2 if half else best))<=1e-12


def upper_witness(record,cuts,records,read,fields):
    value,ordinal,k,site,a,b = record
    # The actual design has no aligned cuts and no duplicate endpoints.
    # Re-sort the two collections instead of replaying the streaming merge.
    edges = sorted(cuts+[e for e,h in records])
    assert edges[-1]==(Q(1),Q(1))
    assert all(l[1]<r[0] for l,r in zip(edges,edges[1:]))
    assert 0<=ordinal<=len(edges)
    if ordinal:
        lo = Q(0) if ordinal==1 else edges[ordinal-2][1]
        hi = edges[ordinal-1][0]
        assert lo<hi
        heat = (lo+hi)/2
    else:
        heat = Q(0)
    chosen = next(h for e,h in records if e[0]>=heat)
    assert chosen[0]==chosen[1]
    assert (read(heat,k),read(chosen[0],k))==(a,b)
    errors = [dist(v,w) for v,w in zip(fields[a],fields[b],strict=True)]
    assert abs(errors[site]-value)<=1e-12 and abs(max(errors)-value)<=1e-12
