"""Absolute-code Boolean closure with and without exact resets."""
from itertools import product
from functools import lru_cache
from gap_interface import closure
from gap_relative import kinds,kind

POINTS = tuple(product(range(3),repeat=2))


def options(t,reset):
    a,b = t
    if reset and a==b:
        return [a]
    return [x for x in range(3) if abs(a-x)<=1 and abs(b-x)<=1]


def step(t,u,a,b,reset):
    return sum(1<<(3*i+j) for i in options(t,reset) for j in options(u,reset)
               if abs((i-t[0])-(j-u[0]))<=a and abs((i-t[1])-(j-u[1]))<=b)


@lru_cache(None)
def compose(x,y):
    out = 0
    for i,j in POINTS:
        if x>>(3*i+j)&1:
            out |= ((y>>(3*j))&7)<<(3*i)
    return out


def shift(t,u,x):
    return frozenset((i-t[0]+1,j-u[0]+1) for i,j in POINTS if x>>(3*i+j)&1)


def compact(t,u,x):
    return sum(1<<(2*i+j) for i,a in enumerate(options(t,True))
               for j,b in enumerate(options(u,True)) if x>>(3*a+b)&1)


def bank():
    edges = {(s,t):{tuple(step(s,t,a,b,r) for r in (False,True))
                    for a,b in product((1,2),repeat=2)}
             for s,t in product(POINTS,repeat=2)}
    known = {(s,t):set() for s,t in edges}
    frontier = [(s,s,tuple(sum(1<<(4*i) for i in options(s,r)) for r in (False,True)))
                for s in POINTS]
    while frontier:
        s,t,pair = frontier.pop()
        if pair in known[s,t]:
            continue
        known[s,t].add(pair)
        x,y = pair
        assert bool(x)==bool(y)
        for u in POINTS:
            for a,b in edges[t,u]:
                frontier.append((s,u,(compose(x,a),compose(y,b))))
    return known


def main():
    known = bank()
    types = kinds(2)
    direct = closure(types)
    labels = {s:kind(*s,2) for s in POINTS}
    parts = {key:{} for key in direct}
    masks = set()
    for (s,t),states in known.items():
        table = parts[labels[s],labels[t]]
        for x,y in states:
            r = shift(s,t,x)
            m = compact(s,t,y)
            assert table.setdefault(r,m)==m
            assert m&6!=6 or m==15
            masks.add(m)
    assert set(range(16))-masks=={6,7,14}
    for (s,t),table in parts.items():
        assert set(table)==direct[s,t]
        contexts = [(p,q) for a,b in product(types,repeat=2)
                    for p in direct[a,s] for q in direct[t,b]]
        # Project arbitrary contexts to attainable sets at the interfaces.
        cases = {(frozenset(v for _,v in p),frozenset(u for u,_ in q)) for p,q in contexts}
        signatures = {}
        for r,m in table.items():
            sig = tuple(any(i in p and j in q for i,j in r) for p,q in cases)
            assert signatures.setdefault(m,sig)==sig
        assert len(set(signatures.values()))==len(signatures)
    joins = forced = 0
    for s,t,u in product(POINTS,repeat=3):
        for (a,b),(c,d) in product(known[s,t],known[t,u]):
            assert (compose(a,c),compose(b,d)) in known[s,u]
            joins += 1
    for s in POINTS:
        if len(options(s,True))==2:
            t = (2,0) if s[0]<s[1] else (0,2)
            for a,b in ((1,2),(2,1)):
                x = step(t,s,a,b,False)
                y = step(s,t,a,b,False)
                target = s[0] if a==1 else s[1]
                assert x==1<<(3+target) and y==1<<(3*target+1)
                forced += 1
    assert step((0,2),(0,0),0,2,False) and not step((0,2),(0,0),0,2,True)
    print('absolute_interfaces',len(known),'joins',joins,'forced_in_both_directions',forced)
    print('masks',*sorted(masks))
    print('zero_limit_control loses feasibility')


if __name__=='__main__':
    main()
