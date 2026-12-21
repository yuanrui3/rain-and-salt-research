"""Reverse elimination on a chain of local collision penalties."""


def audit(ranges,items):
    base = 0
    unary = [[] for _ in ranges]
    edges = [[] for _ in ranges]
    nodes = [{lo} for lo,_ in ranges]
    for a,b,w in items:
        if any(a<lo and hi<=b for lo,hi in ranges):
            continue
        hits = []
        for i,(lo,hi) in enumerate(ranges):
            l,r = max(lo,a+1),min(hi,b)
            if l<=r:
                hits.append(i)
                nodes[i].add(l)
                if r<hi:
                    nodes[i].add(r+1)
        if not hits:
            base += w
        elif len(hits)==1:
            unary[hits[0]].append((a,b,w))
        else:
            i,j = hits
            assert j==i+1
            edges[i].append((a,b,w))
    if not nodes:
        return base,base
    suffix = {None:(base,base)}
    for i in reversed(range(len(nodes))):
        out = {}
        for x in nodes[i]:
            local = sum(w for a,b,w in unary[i] if not a<x<=b)
            values = []
            for y,(small,large) in suffix.items():
                charge = local+sum(w for a,b,w in edges[i] if not a<x<=b and not a<y<=b)
                values.append((charge+small,charge+large))
            out[x] = min(v[0] for v in values),max(v[1] for v in values)
        suffix = out
    return min(x for x,y in suffix.values()),max(y for x,y in suffix.values())
