"""Exact common transcripts for families with bounded error changes."""
from itertools import combinations,product
from mixed_wash import closure


def propagate(rows,n,r,d):
    windows = []
    steps = []
    for t,col in enumerate(zip(*rows,strict=True)):
        lo,hi = max(0,max(col)-r),min(n,min(col)+r)
        if lo>hi:
            return None,('point',t,t)
        left = right = t
        if t:
            jump = [s[t]-s[t-1] for s in rows]
            a,b = max(jump)-d,min(jump)+d
            if a>b:
                return None,('step',t-1,t)
            steps.append((a,b))
            u,v,i,j = windows[-1]
            if u+a>lo:
                lo,left = u+a,i
            if v+b<hi:
                hi,right = v+b,j
            if lo>hi:
                if left<t:
                    return None,('lower',left,t)
                return None,('upper',right,t)
        windows.append((lo,hi,left,right))
    path = [windows[-1][0]]
    for (a,b),(lo,hi,_,_) in zip(reversed(steps),reversed(windows[:-1]),strict=True):
        x = max(lo,path[-1]-b)
        assert x<=min(hi,path[-1]-a)
        path.append(x)
    return tuple(reversed(path)),None


def verify(rows,n,r,d,certificate):
    kind,i,j = certificate
    start = [s[i] for s in rows]
    finish = [s[j] for s in rows]
    deltas = [[s[t+1]-s[t] for s in rows] for t in range(i,j)]
    if kind=='point':
        assert max(start)-min(start)>2*r
    elif kind=='step':
        assert max(deltas[0])-min(deltas[0])>2*d
    elif kind=='lower':
        needed = sum(max(dx)-d for dx in deltas)
        assert max(0,max(start)-r)+needed>min(n,min(finish)+r)
    else:
        assert kind=='upper'
        allowed = sum(min(dx)+d for dx in deltas)
        assert min(n,min(start)+r)+allowed<max(0,max(finish)-r)


def support(row,n,r,d):
    for word in product(range(n+1),repeat=len(row)):
        e = [x-y for x,y in zip(word,row,strict=True)]
        if max(map(abs,e))<=r and all(abs(a-b)<=d for a,b in zip(e,e[1:])):
            yield word


def test(rows,n,r,d):
    sets = {s:set(support(s,n,r,d)) for s in rows}
    total = pairs = joint = 0
    for a,b,c in combinations(rows,3):
        triple = a,b,c
        total += 1
        pairs += all(not sets[u].isdisjoint(sets[v]) for u,v in combinations(triple,2))
        common = sets[a]&sets[b]&sets[c]
        joint += bool(common)
        path,certificate = propagate(triple,n,r,d)
        assert (path,certificate)==propagate((c,b,a,c),n,r,d)
        assert bool(common)==(path is not None)
        if common:
            assert path in common
        else:
            verify(triple,n,r,d,certificate)
    print(n,len(rows[0]),r,d,total,pairs,joint,pairs-joint)


def main():
    print('cap length R D triples pairwise joint false_positive')
    for size,r,d in product((1,2,3),range(3),range(3)):
        test(list(product(range(3),repeat=size)),2,r,d)
    test(sorted(closure(3,(2,3))),3,1,1)
    rows = ((0,0),(2,2),(0,2))
    for pair in combinations(rows,2):
        assert propagate(pair,2,1,1)[0] is not None
    assert propagate(rows,2,1,1)==(None,('lower',0,1))


if __name__=='__main__':
    main()
