"""Check periodic disagreement and delayed disagreement separately."""
from collections import deque

BITS = (2,3,4,6,8,10,12)


def advance(i,g):
    q,r = divmod(3*i+g,4)
    return q+int(r==3 or (r==2 and q%2==1))


def graph(p):
    s = 1<<p
    paths = {(0,s):''}
    queue = deque(paths)
    edges = {}
    while queue:
        v = queue.popleft()
        edges[v] = {}
        for bit in (0,1):
            u = tuple(advance(i,bit*s) for i in v)
            if u[0]==u[1]:
                continue  # Omit the no-split sink from traversals.
            edges[v][str(bit)] = u
            if u not in paths:
                if len(paths)>=500000:
                    raise OverflowError('unresolved')
                paths[u] = paths[v]+str(bit)
                queue.append(u)
    return edges,paths


def cycle(edges,start):
    queue = deque([(start,'')])
    seen = {start}
    while queue:
        v,word = queue.popleft()
        for bit,u in edges[v].items():
            if u==start:
                return word+bit
            if u not in seen:
                seen.add(u)
                queue.append((u,word+bit))
    return None


def classify(p):
    edges,paths = graph(p)
    split = [v for v in paths if v[0]<(1<<(p-1))<=v[1]]
    witnesses = []
    # A gap above four must shrink. Smaller gaps cannot cross above four.
    for v in split:
        if v[1]-v[0]<=4:
            period = cycle(edges,v)
            if period:
                witnesses.append((paths[v],period))
    if witnesses:
        return len(edges),len(split),witnesses,True
    # Restrict to ancestors of splits, then strip vertices with no live successors.
    parents = {v:set() for v in edges}
    for v in edges:
        for u in edges[v].values():
            parents[u].add(v)
    live = set(split)
    frontier = list(split)
    while frontier:
        for u in parents[frontier.pop()]:
            if u not in live:
                live.add(u)
                frontier.append(u)
    todo = [v for v in live if live.isdisjoint(edges[v].values())]
    while todo:
        v = todo.pop()
        if v in live:
            live.remove(v)
            todo.extend(u for u in parents[v] if u in live and live.isdisjoint(edges[u].values()))
    return len(edges),len(split),witnesses,bool(live)


def report():
    for p in BITS:
        size,split,loops,late = classify(p)
        print(p,size,split,len(loops),int(late))
        if loops:
            path,period = min(loops,key=lambda w:len(w[0])+len(w[1]))
            print('witness',path or '-',period)


if __name__=='__main__':
    report()
