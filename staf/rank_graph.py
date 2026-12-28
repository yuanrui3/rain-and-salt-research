"""Confusable time and schedule contexts of fixed synthetic records."""
from collections import Counter
from itertools import combinations,product
import numpy as np
from rank_group import trace
from rank_time import panels
from rank_budget import data_for,partition
from rank_gain_check import invert,byte,L,U
from rank_frontier_check import conflict
from rank_budget_check import reject
from rank_count import positions
from ring_ranks import smallest,compact

SEVEN = (2,3,4,22,32,41,61)


def context(i):
    return 3*(int(i)//96)+(int(i)//2)%3


def diagonal(raw):
    rows = {}
    for (a,b),data in trace(raw).items():
        if a==b:
            rows.update(data)
    masks = set()
    for m in sorted(rows,key=lambda v:(v.bit_count(),v)):
        if any(r&m==r for r in masks):
            continue
        g,i,j = rows[m]
        assert context(i)==context(j) and L<=g<=U
        assert conflict(raw[0,i],raw[1,j],g)==m and m
        masks.add(m)
    ids = smallest(compact(positions(m) for m in masks))
    assert reject(masks,len(ids)-1)
    assert all(context(i)!=context(j) for i,j in inverse(raw,ids))
    print('diagonal',15*32**2,'constraints',len(masks),'minimum',len(ids),*ids)


def inverse(raw,ids):
    maybe = np.ones((480,480),bool)
    for p in ids:
        lo = np.array([[byte(x*L) for x in row] for row in raw[:,:,p,0]])
        hi = np.array([[byte(x*U) for x in row] for row in raw[:,:,p,1]])
        maybe &= (lo[0,:,None]<=hi[1])&(lo[1]<=hi[0,:,None])
    pairs = set()
    for i,j in np.argwhere(maybe):
        x,y = raw[0,i,list(ids)],raw[1,j,list(ids)]
        if invert(x,y) or all(byte(U*max(a,c))<=byte(U*min(b,d))
                              for (a,b),(c,d) in zip(x,y,strict=True)):
            pairs.add((int(i),int(j)))
    return pairs


def sweep(raw,ids):
    box,events = partition(raw,L,U)
    bad = np.zeros((480,480),int)
    def separated(p):
        x,y = box[0,:,p],box[1,:,p]
        return (x[:,0,None]>y[:,1])|(x[:,1,None]<y[:,0])
    for p in ids:
        bad += separated(p)
    seen = bad==0
    for _,updates in sorted(events.items()):
        touched = set()
        for (h,i,p,k),v in updates:
            if p not in ids:
                continue
            touched.add((h,i))
            line = bad[:,i] if h else bad[i]
            x = box[h,i,p]
            y = box[1-h,:,p]
            line -= (x[0]>y[:,1])|(x[1]<y[:,0])
            x[k] = v
            line += (x[0]>y[:,1])|(x[1]<y[:,0])
        # Inspect only after every update at this gain, including ties.
        for h,i in touched:
            if h:
                seen[:,i] |= bad[:,i]==0
            else:
                seen[i] |= bad[i]==0
    return set(map(tuple,np.argwhere(seen)))


def counts(n,edges):
    adj = [set() for _ in range(n)]
    for a,b in edges:
        adj[a].add(b)
        adj[b].add(a)
    colors = {}
    sizes = []
    ok = True
    for start in range(n):
        if start in colors:
            continue
        colors[start] = 0
        stack = [start]
        size = [0,0]
        while stack:
            i = stack.pop()
            size[colors[i]] += 1
            for j in adj[i]:
                if j not in colors:
                    colors[j] = 1-colors[i]
                    stack.append(j)
                elif colors[j]==colors[i]:
                    ok = False
        sizes.append(tuple(sorted(size)))
    hist = Counter({0:1}) if ok else Counter()
    for a,b in sizes:
        nxt = Counter()
        for k,v in hist.items():
            nxt[k+a] += v
            nxt[k+b] += v
        hist = nxt
    ideal = Counter()
    for k,v in hist.items():
        ideal[min(k,n-k)] += v
    brute = Counter()
    for mask in range(0,1<<n,2):
        if all(((mask>>i)^(mask>>j))&1 for i,j in edges):
            k = mask.bit_count()
            brute[min(k,n-k)] += 1
    assert ideal==Counter({k:2*v for k,v in brute.items()})
    return sizes,brute


def received(word,erase):
    out = {word}
    for i,b in enumerate(word):
        out.add(word[:i]+('?' if erase else str(1-int(b)))+word[i+1:])
    return out


def width(erase):
    for k in range(4):
        balls = [received(''.join(w),erase) for w in product('01',repeat=k)]
        if any(a.isdisjoint(b) for a,b in combinations(balls,2)):
            assert balls[0].isdisjoint(balls[-1])
            return k
    raise AssertionError


def main():
    assert not counts(1,[(0,0)])[1]
    assert not counts(3,[(0,1),(1,2),(2,0)])[1]
    assert counts(3,[])[1]=={0:1,1:3}
    assert counts(5,[(0,1),(2,3)])[1]=={2:4}
    raw = data_for(panels())
    diagonal(raw)
    for ids in (SEVEN,tuple(range(64))):
        pairs = inverse(raw,ids)
        assert pairs==sweep(raw,ids)
        edges = sorted({tuple(sorted((context(i),context(j)))) for i,j in pairs})
        sizes,hist = counts(15,edges)
        assert edges and all((a%3==0)!=(b%3==0) for a,b in edges)
        print('bytes',len(ids),'matches',len(pairs),'edges',len(edges),
              'components',len(sizes),'labels',sum(hist.values()))
        print('edges',*[f'{a}-{b}' for a,b in edges])
        print('class_size_0_to_7',*[hist[k] for k in range(8)])
    for erase in (False,True):
        k = width(erase)
        print('erasure' if erase else 'substitution',k,'bits',56+k,'padded',(56+k+7)//8)


if __name__=='__main__':
    main()
