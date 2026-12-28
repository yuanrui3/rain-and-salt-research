"""Surface identity required by fixed summaries of weather order."""
from itertools import product,combinations
from pathlib import Path
import runpy

from ring_phase import build
from ring_decode import make
from ring_matching import realize


def color(n,edges):
    adj = [{j for j in range(n) if (min(i,j),max(i,j)) in edges} for i in range(n)]
    def search(a,m):
        if len(a)==n:
            return tuple(a[i] for i in range(n))
        used = {i:{a[j] for j in adj[i] if j in a} for i in range(n) if i not in a}
        i = max(used,key=lambda j:(len(used[j]),len(adj[j]),-j))
        for v in range(min(m,1+len(set(a.values())))):
            if v not in used[i]:
                result = search({**a,i:v},m)
                if result is not None:
                    return result
    for m in range(1,n+1):
        answer = search({},m)
        if answer is not None:
            assert all(answer[i]!=answer[j] for i,j in edges)
            assert len(set(answer))==m
            proof = next((z for z in combinations(range(n),m)
                          if all(p in edges for p in combinations(z,2))),None)
            return m,answer,proof
    raise AssertionError


def toys():
    options = list(combinations(range(4),2))
    for mask in range(64):
        edges = {p for i,p in enumerate(options) if mask>>i&1}
        expected = min(len(set(v)) for v in product(range(4),repeat=4)
                       if all(v[i]!=v[j] for i,j in edges))
        assert color(4,edges)[0]==expected


def summarize(row,name,n):
    _,box,raw = make(row[:,:n])
    order = [sorted(range(k,len(box),n),key=lambda i:raw[i][0]) for k in range(n)]
    for seq in order:
        assert all(box[i][0]<=box[j][0] and box[i][1]<=box[j][1] for i,j in zip(seq,seq[1:]))
    if name=='registered':
        idx = range(len(box))
    elif name=='two':
        idx = [order[1][14],order[2][15]]
    else:
        idx = [i for seq in order for i in seq[-2 if name=='top' else 0:]]
    return [(box[i],raw[i]) for i in idx]


def compatible(x,y):
    return all(a<=d and c<=b for ((a,b),_),((c,d),_) in zip(x,y,strict=True))


def certify(x,y):
    # Within a lamp, minima and maxima increase with underlying brightness.
    # The larger lower endpoint at each selected rank is already nondecreasing.
    # Fill preceding omitted ranks by their own lower endpoints.
    for ((a,b),u),((c,d),v) in zip(x,y,strict=True):
        for r in (u,v):
            realize(max(a,c),r)


def by_codes(X,Y):
    keep = [(1<<len(Y))-1]*len(X)
    for col,(left,right) in enumerate(zip(zip(*X),zip(*Y),strict=True)):
        masks = [0]*256
        for j,((a,b),_) in enumerate(right):
            for v in range(a,b+1):
                masks[v] |= 1<<j
        for i,((a,b),_) in enumerate(left):
            possible = 0
            for m in masks[a:b+1]:
                possible |= m
            keep[i] &= possible
    return {(i,j) for i,m in enumerate(keep) for j in range(len(Y)) if m>>j&1}


def check(data,name,n):
    X,Y = [[summarize(surface[h,t],name,n) for surface in data for t in range(6)] for h in range(2)]
    pairs = {(i,j) for i,x in enumerate(X) for j,y in enumerate(Y) if compatible(x,y)}
    assert pairs==by_codes(X,Y)
    if name=='two':
        def values(row):
            return set(product(*(range(a,b+1) for (a,b),_ in row)))
        xx,yy = [list(map(values,z)) for z in (X,Y)]
        assert pairs=={(i,j) for i,x in enumerate(xx) for j,y in enumerate(yy) if x&y}
    for i,j in pairs:
        certify(X[i],Y[j])
    surfaces = {(i//6,j//6) for i,j in pairs}
    assert all(a!=b for a,b in surfaces)
    edges = {tuple(sorted(p)) for p in surfaces}
    m,assignment,proof = color(16,edges)
    assert all(assignment[a]!=assignment[b] for a,b in surfaces)
    bits = 8*len(X[0])+(m-1).bit_length()
    first = 'none'
    if pairs:
        i,j = min(pairs)
        first = f'{i//6},{i%6}/{j//6},{j%6}'
    print(n,name,len(pairs),len(surfaces),len({a for a,b in surfaces}),
          len({b for a,b in surfaces}),first,len(edges),m,bits,(bits+7)//8)
    print('labels',*assignment,'clique',*(proof or ('search',)))
    return pairs


def main():
    toys()
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    data = [build(study,model,rime,i) for i in range(16)]
    print('lamps record pairs ordered_surfaces AB BA first edges labels bits bytes')
    two = check(data,'two',4)
    for n in (4,5):
        current = [check(data,name,n) for name in ('top','sorted','registered')]
        assert two>=current[0]>=current[1]>=current[2]
        if n==5:
            assert all(a>=b for a,b in zip(previous,current))
        previous = current


if __name__=='__main__':
    main()
