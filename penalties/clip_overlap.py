"""Extremal overlap between two tied balanced selections."""
from itertools import combinations,product
from clip_allocation import recover,assess,solve


def cutoff(v):
    n = len(v)//2
    threshold = sorted(v,reverse=True)[n-1]
    return {i for i,x in enumerate(v) if x>threshold},{i for i,x in enumerate(v) if x==threshold}


def maximum(a,b):
    n = len(a)//2
    f,t = cutoff(a)
    g,u = cutoff(b)
    order = sorted(t,key=lambda i:(i not in g,i not in u,i))
    x = f|set(order[:n-len(f)])
    y = g|set(sorted(u,key=lambda i:(i not in x,i))[:n-len(g)])
    return x,y


def limits(a,b):
    x,y = maximum(a,[-j for j in b])
    return [(x,set(range(len(b)))-y),maximum(a,b)]


def fixtures():
    for size,levels in ((4,3),(6,2)):
        sets = [set(x) for x in combinations(range(size),size//2)]
        def best(v):
            scores = [sum(v[i] for i in ids) for ids in sets]
            return [s for s,r in zip(sets,scores) if r==max(scores)]
        values = list(product(range(levels),repeat=size))
        winners = {x:best(x) for x in values}
        for a,b in product(values,repeat=2):
            counts = [len(x&y) for x in winners[a] for y in winners[b]]
            pairs = limits(a,b)
            assert all(x in winners[a] and y in winners[b] for x,y in pairs)
            assert [len(x&y) for x,y in pairs]==[min(counts),max(counts)]


def run():
    fixtures()
    terms = [t['both','main'] for _,t in recover()]
    for s,label in [(1,'maximum'),(-1,'minimum')]:
        slopes = [[s*(b-a) for a,b in rows] for rows in terms]
        for i,v in enumerate(slopes):
            f,t = cutoff(v)
            print(label,i,len(f),len(t),len(v)-len(f)-len(t),82-len(f))
        for name,(x,y) in zip(('least','most'),limits(*slopes)):
            for ids,rows in zip((x,y),terms):
                assert assess(rows,ids)==solve(rows)[2 if s==1 else 1]
            print(label,name,len(x&y))


if __name__=='__main__':
    run()
