"""Two graph constructions for a single movable barrier. Integer thresholds."""
from collections import deque
from heapq import heappop, heappush
from itertools import product

SITES = tuple(product(range(4),repeat=2))
SOURCE = (0,1)


def triangle_graph(opened,leak=False):
    graph = {v:{} for v in SITES}
    for x,y in product(range(3),repeat=2):
        a,b,c,d = (x,y),(x+1,y),(x,y+1),(x+1,y+1)
        for face in ((a,b,c),(b,c,d)):
            for p,q in zip(face,face[1:]+face[:1]):
                crest = 0
                if {p[0],q[0]} == {1,2}:
                    crest = 3
                    if opened and p[1]==q[1]==1:
                        crest = 1
                    if leak and p[1]!=q[1]:
                        crest = 0
                graph[p][q] = graph[q][p] = crest
    return graph


def traverse(graph,stage):
    heights = (2,1,2,3)
    if stage < heights[SOURCE[1]]:
        return set()
    seen = {SOURCE}
    queue = deque(seen)
    while queue:
        p = queue.popleft()
        for q,crest in graph[p].items():
            if crest<=stage and heights[q[1]]<=stage and q not in seen:
                seen.add(q)
                queue.append(q)
    return seen


def thresholds(opened):
    # Construct paths from grid offsets without consulting triangle_graph.
    origin = (0,1)
    costs = {origin:1}
    pending = [(1,origin)]
    while pending:
        cost,(x,y) = heappop(pending)
        if costs[x,y]!=cost:
            continue
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(-1,1),(1,-1)):
            a,b = x+dx,y+dy
            if not (0<=a<4 and 0<=b<4):
                continue
            level = max(cost,1+abs(b-1))
            if (a<2)!=(x<2) and not (opened and b==y==1):
                level = max(3,level)
            if level < costs.get((a,b),float('inf')):
                costs[a,b] = level
                heappush(pending,(level,(a,b)))
    return tuple(costs[v] for v in SITES)
