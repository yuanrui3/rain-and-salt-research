"""Independent shortest word check on ordinary state pairs."""
from collections import deque
from itertools import combinations


def witness(table):
    n = len(table)-1
    if n<1:
        raise ValueError('Expected two or more states')
    if len(set(table))==1:
        return None
    def gap(i):
        return table[min(n,i+1)]-table[i]
    def step(i,d):
        return min(n,max(0,i+d))
    queue = deque()
    parent = {}
    distance = {}
    reverse = {}
    for d in (-1,1):
        for k in range(n+1):
            reverse.setdefault((step(k,d),d),[]).append(k)
    for a,b in combinations(range(n+1),2):
        if gap(a)!=gap(b):
            distance[a,b] = 0
            queue.append((a,b))
    while queue:
        i,j = queue.popleft()
        for d in (-1,1):
            for a in reverse.get((i,d),()):
                for b in reverse.get((j,d),()):
                    assert a<b
                    if (a,b) not in distance:
                        distance[a,b] = distance[i,j]+1
                        parent[a,b] = d
                        queue.append((a,b))
    assert len(distance)==n*(n+1)//2
    h = max(distance.values())
    pair = min(k for k,v in distance.items() if v==h)
    word = []
    a,b = pair
    while (a,b) in parent:
        assert gap(a)==gap(b)
        d = parent[a,b]
        word.append(d)
        a,b = step(a,d),step(b,d)
    assert gap(a)!=gap(b) and len(word)==h
    return pair,tuple(word)
