"""Site labels for recovering a level in a known axial neighborhood."""
from itertools import combinations
from probe_noise import regions,fields,rounded,reference


def graph(codes,groups,r):
    out = [set() for _ in codes]
    expanded = []
    for row in codes:
        possible = {}
        for level,v in enumerate(row):
            for z in range(max(0,v-r),min(255,v+r)+1):
                assert possible.setdefault(z,level)==level
        expanded.append(possible)
    pairs = {pair for group in groups for pair in combinations(group,2)}
    for a,b in combinations(range(len(codes)),2):
        x,y = reference.POINTS[a]
        u,v = reference.POINTS[b]
        assert ((a,b) in pairs)==(abs(x-u)+abs(y-v)<=2)
        if (a,b) not in pairs:
            continue
        conflict = any(expanded[a][z]!=expanded[b][z] for z in expanded[a].keys()&expanded[b].keys())
        direct = any(abs(s-t)<=2*r for i,s in enumerate(codes[a]) for j,t in enumerate(codes[b]) if i!=j)
        assert direct==conflict
        if conflict:
            out[a].add(b)
            out[b].add(a)
    return out,expanded


def clique(adj):
    best = ()
    def visit(selected,left):
        nonlocal best
        if len(selected)>len(best):
            best = selected
        while left and len(selected)+len(left)>len(best):
            i = min(left)
            left.remove(i)
            visit(selected+(i,),left&adj[i])
    visit((),set(range(len(adj))))
    return best


def local(adj,groups):
    for size in range(5,0,-1):
        for group in groups:
            for sub in combinations(group,size):
                if all(j in adj[i] for i,j in combinations(sub,2)):
                    return sub


def greedy(adj):
    colors = {}
    for i in sorted(range(len(adj)),key=lambda j:(-len(adj[j]),j)):
        blocked = {colors[j] for j in adj[i] if j in colors}
        colors[i] = next(k for k in range(len(blocked)+1) if k not in blocked)
    return colors


def verify(colors,groups,adj,expanded):
    assert all(colors[i]!=colors[j] for i,row in enumerate(adj) for j in row)
    for group in groups:
        answers = {}
        for i in group:
            for z,level in expanded[i].items():
                assert answers.setdefault((colors[i],z),level)==level
    return len(set(colors.values()))


def main():
    groups = regions()['near']
    fixed = {i:(x+2*y)%5 for i,(x,y) in enumerate(reference.POINTS)}
    assert all(len({fixed[k] for k in g})==len(g) for g in groups)
    print('mode radius edges lower upper fixed greedy local_clique graph_clique')
    for mode in ('neural','reference','base'):
        q = rounded(fields(mode)[0],8)[0].tolist()
        for r in (0,1):
            adj,expanded = graph(q,groups,r)
            lc,c = local(adj,groups),clique(adj)
            assert len(lc)<=len(c)
            k = verify(fixed,groups,adj,expanded)
            j = verify(greedy(adj),groups,adj,expanded)
            print(mode,r,sum(map(len,adj))//2,len(c),min(k,j),k,j,
                  ','.join(map(str,lc)),','.join(map(str,c)))


if __name__=='__main__':
    main()
