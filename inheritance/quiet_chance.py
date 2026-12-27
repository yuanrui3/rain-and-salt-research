"""Split probability from two ordered marginals and common-goal histories."""
from fractions import Fraction as F
from quiet_storage import advance,graph,BITS


def marginal(p):
    s = 1<<p
    edges = [(advance(i,0),advance(i,s)) for i in range(s+1)]
    def upper(start):
        masses = [0]*(s+1)
        masses[start] = 1
        for n in range(128):
            assert sum(masses)==1<<n
            yield sum(masses[s//2:])
            nxt = [0]*(s+1)
            for v,(i,j) in zip(masses,edges):
                nxt[i] += v
                nxt[j] += v
            masses = nxt
    return [u-l for u,l in zip(upper(s),upper(0))]


def closure(seeds,parents):
    seen = set(seeds)
    stack = list(seen)
    while stack:
        for v in parents[stack.pop()]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return seen


def pairs(p):
    edges,_ = graph(p)
    parents = {v:[] for v in edges}
    for v,targets in edges.items():
        for u in targets.values():
            parents[u].append(v)
    can_merge = closure((v for v in edges if len(edges[v])<2),parents)
    t = 1<<(p-1)
    can_split = closure((v for v in edges if v[0]<t<=v[1]),parents)
    safe = closure(can_merge | (edges.keys()-can_split),parents)
    current = {(0,2*t):1}
    counts = []
    for n in range(128):
        counts.append(sum(k for (x,y),k in current.items() if x<t<=y))
        if n==127:
            break
        nxt = {}
        for v,k in current.items():
            for w in edges[v].values():
                nxt[w] = nxt.get(w,0)+k
        current = nxt
    return counts,sum(current.values()),len(edges)-len(can_merge),len(edges)-len(safe)


def matched(p):
    s = 1<<p
    paths = [(0,0,s)]
    for n in range(18):
        lost = extra = hits = 0
        den = 4**n
        gap = 3**n
        for z,x,y in paths:
            exact = 2*z<den<=2*(z+gap)
            fixed = 2*x<s<=2*y
            hits += exact
            lost += exact and not fixed
            extra += fixed and not exact
        yield hits,lost,extra
        if n<17:
            paths = [(3*z+g*den,advance(x,g*s),advance(y,g*s))
                     for z,x,y in paths for g in (0,1)]


def mean(nums):
    return sum(F(v,2**i) for i,v in enumerate(nums))


def report(check=None):
    for p in BITS:
        counts = marginal(p)
        joint,unequal,trapped,unsafe = pairs(p)
        assert counts==joint
        exact,lost,extra = zip(*matched(p))
        assert all(c==e-l+a for c,e,l,a in zip(counts,exact,lost,extra))
        if check:
            check(p,counts,unequal,exact,lost,extra)
        if p==BITS[0]:
            print('exact',mean(exact),F(exact[17],2**17))
        fmt = lambda v:format(float(v),'.7g')
        print(p,mean(counts[:18]),mean(lost),mean(extra),fmt(F(counts[17],2**17)),
              fmt(mean(counts)),fmt(F(counts[-1],2**127)),fmt(F(unequal,2**127)),trapped,unsafe)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
