"""Split each sign region and reserve a separate check for every root box."""
from clip_margin import locate,F,value,separated


def windows(pieces,roots):
    lower = pieces[0][0]
    upper = pieces[-1][1]
    edges = [lower]+[t for l,r,_ in roots for t in (l,r)]+[upper]
    assert all(l<=r for l,r in zip(edges,edges[1:]))
    for i,(l,r) in enumerate(zip(edges,edges[1:])):
        if l==r:
            assert i%2
            continue
        blocks = [(max(l,a),min(r,b),p,q) for a,b,p,q in pieces if b>l and a<r]
        assert blocks[0][0]==l and blocks[-1][1]==r
        yield i,blocks


def decide(blocks,h2):
    for l,r,p,q in blocks:
        t = F(l+r,2)
        if separated(value(p,t),value(q,t),h2):
            return t
    unknown = False
    for l,r,p,q in blocks:
        x = locate(p,q,h2,l,r)
        if x is None:
            unknown = True
        elif x is not False:
            return x
    return None if unknown else False
