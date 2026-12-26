"""Breadth-first enumeration of prescribed changes from each known pair."""
from itertools import combinations_with_replacement, product
from known_pair import advance, classes, encode, endpoints


def move(state,delta,n):
    return tuple(max(0,min(n,x+delta)) for x in state)


def reachable(state,n):
    queue = [state]
    seen = {state}
    for s in queue:
        for delta in (-1,1):
            t = move(s,delta,n)
            if t not in seen:
                queue.append(t)
                seen.add(t)
    return seen


pairs = 0
for n in range(8):
    maps = reachable(tuple(range(n+1)),n)
    for x,y in combinations_with_replacement(range(n+1),2):
        pairs += 1
        d = y-x
        states = reachable((x,y),n)
        assert {b-a for a,b in states} == set(range(d+1))
        assert {encode(n,d,a,b) for a,b in states} == set(range(classes(n,d)))
        for a,b in states:
            code = encode(n,d,a,b)
            assert endpoints(n,d,code) == ((a,b) if a<b else (0,0))
            for delta in range(-n-1,n+2):
                assert advance(n,d,code,delta)==encode(n,d,*move((a,b),delta,n))
        if n<=5:
            for table in product((0,1),repeat=n+1):
                answers = {tuple(table[g[b]]-table[g[a]] for g in maps) for a,b in states}
                assert len(answers)==(1 if len(set(table))==1 else classes(n,d))

assert classes(255,0)==1 and classes(255,1)==256 and classes(255,255)==32641
for k in range(32641):
    assert encode(255,255,*endpoints(255,255,k))==k
for bad in (lambda: classes(3,4),lambda: encode(3,1,0,2),lambda: endpoints(3,0,1)):
    try:
        bad()
    except ValueError:
        continue
    raise AssertionError('Invalid input accepted')
print(pairs,'starting pairs checked plus all widest byte-chain labels')
