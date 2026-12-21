"""Exact intersection of a line with finitely many boxes in up to three dimensions."""
from fractions import Fraction as F
from itertools import permutations, product


def dot(a, b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def clip(vertices, cut):
    kept = []
    for u,v in zip(vertices, vertices[1:]+vertices[:1]):
        a,b = dot(u,cut),dot(v,cut)
        if a >= 0:
            kept.append(u)
        if a*b < 0:
            kept.append(tuple((a*y-b*x)/(a-b) for x,y in zip(u,v)))
    return list(dict.fromkeys(kept))


def edge(boxes, w, i, j):
    # offset[j] <= offset[i]+w[i]*upper[i]-w[j]*lower[j]
    return min((w[i]*row[i][1]-w[j]*row[j][0], k) for k,row in enumerate(boxes))


def obstruction(boxes, w):
    d = len(w)
    edges = {(i,j):edge(boxes,w,i,j) for i,j in permutations(range(d),2)}
    for size in range(2,d+1):
        for ring in permutations(range(d),size):
            if ring[0] != min(ring):
                continue
            cycle = tuple((i,j,edges[i,j][1]) for i,j in zip(ring,ring[1:]+ring[:1]))
            if sum(edges[i,j][0] for i,j,_ in cycle) < 0:
                return cycle
    return None


def coefficients(boxes, cycle):
    cut = [F(0)]*len(boxes[0])
    for i,j,k in cycle:
        cut[i] += boxes[k][i][1]
        cut[j] -= boxes[k][j][0]
    return tuple(cut)


def oriented(boxes):
    d = len(boxes[0])
    vertices = [tuple(F(i==j) for i in range(d)) for j in range(d)]
    cuts = []
    while vertices:
        w = tuple(sum(col)/len(vertices) for col in zip(*vertices))
        cycle = obstruction(boxes,w)
        if cycle is None:
            assert min(w)>0
            offsets = [F(0)]*d
            for _ in range(d-1):
                for i,j in permutations(range(d),2):
                    offsets[j] = min(offsets[j],offsets[i]+edge(boxes,w,i,j)[0])
            scalars = [max(a*l+b for a,b,(l,h) in zip(w,offsets,row)) for row in boxes]
            points = [tuple((s-b)/a for a,b in zip(w,offsets)) for s in scalars]
            return points, ()
        cuts.append(cycle)
        cut = coefficients(boxes,cycle)
        assert dot(w,cut)<0
        vertices = clip(vertices,cut)
    return None,tuple(cuts)


def solve(rows):
    boxes = tuple(tuple((F(l),F(h)) for l,h in row) for row in rows)
    d = len(boxes[0])
    assert 1 <= d <= 3 and all(len(row)==d and all(l<=h for l,h in row) for row in boxes)
    free, fixed = [], {}
    for j,col in enumerate(zip(*boxes)):
        lo,hi = max(l for l,h in col),min(h for l,h in col)
        if lo <= hi:
            fixed[j] = lo
        else:
            free.append(j)
    if not free:
        return [tuple(fixed.values())]*len(boxes), {}
    rejected = {}
    for rest in product((1,-1),repeat=len(free)-1):
        signs = (1,)+rest
        transformed = [tuple((l,h) if s==1 else (-h,-l)
                             for (l,h),s in zip((row[j] for j in free), signs)) for row in boxes]
        points, cuts = oriented(transformed)
        if points is not None:
            lifted = []
            for p in points:
                output = dict(fixed)
                output.update({j:s*x for j,s,x in zip(free,signs,p)})
                lifted.append(tuple(output[j] for j in range(d)))
            return lifted,{}
        rejected[signs] = cuts
    return None,rejected
