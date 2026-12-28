"""Local exchanges of assigned stamped rows with exact updates."""
from linkage import HERE,sha256,c,np,prepare,one,count,EPS
from registration_trace import evaluate

PLAN='49676e5e31c92872d8db5bfe9bc2e4eac57d890656a0af3668eb79bd01bb9141'

def seeds(bins,costs):
    known=set()
    for k in range(101):
        ids=tuple(map(int,one(bins,costs,k)[-1]))
        if ids not in known:
            yield str(k),ids
            known.add(ids)
    prior=tuple(map(int,(HERE/'linkage.txt').read_text().splitlines()[-1].split()[-1].split(',')))
    if prior not in known:
        yield 'prior',prior

def setup(bins,costs):
    edges=[{} for _ in range(221)]
    unit=max(u for t in (3,7) for a,u in costs[t])
    for h,g in enumerate(bins):
        for i,s in enumerate(g):
            for j,t in enumerate(g):
                if sum((c.f.XY[s]-c.f.XY[t])**2)<=1:
                    edges[s][t]=tuple(-a[i,j]*(unit//u) for a,u in (costs[v][h] for v in (3,7)))
    return edges,unit

def paths(edges,ids,n,x,y,depth,path):
    if not depth:
        yield ids,n,x,y,path
        return
    inv=[0]*221
    for i,j in enumerate(ids):
        inv[j]=i
    for i,a in enumerate(ids):
        for j in sorted(inv[b] for b in edges[i] if inv[b]>i and a in edges[inv[b]]):
            b=ids[j]
            m=n+(i!=b)+(j!=a)-(i!=a)-(j!=b)
            if m+2*(depth-1)<44 or m-2*(depth-1)>=78:
                continue
            dx,dy=(edges[i][b][k]+edges[j][a][k]-edges[i][a][k]-edges[j][b][k] for k in (0,1))
            trial=ids[:i]+(b,)+ids[i+1:j]+(a,)+ids[j+1:]
            yield from paths(edges,trial,m,x+dx,y+dy,depth-1,path+[(i,j)])

def main():
    assert __debug__ and sha256((HERE/'LinkageSwapPlan.md').read_bytes()).hexdigest()==PLAN
    bins,costs=prepare(c.trial.fit(*c.trial.training()))
    edges,unit=setup(bins,costs)
    start=list(seeds(bins,costs))
    best=78
    winner=('prior',[],dict(start)['prior'])
    seen=set()
    for depth in range(3):
        for tag,seed in start:
            x,y=map(sum,zip(*(edges[i][a] for i,a in enumerate(seed))))
            for ids,n,a,b,path in paths(edges,seed,sum(i!=j for i,j in enumerate(seed)),x,y,depth,[]):
                if not 44<=n<best or bytes(ids) in seen:
                    continue
                seen.add(bytes(ids))
                if min(a,b)*10**12>221*unit:
                    best=n
                    winner=(tag,path,ids)
                if best==44 or len(seen)==500000:
                    break
            if best==44 or len(seen)==500000:
                break
        if best==44 or len(seen)==500000:
            break
    tag,path,ids=winner
    gaps=[evaluate(bins,costs[t],ids) for t in (3,7,8)]
    assert min(gaps)>EPS and best==count(np.array(ids))
    print('seeds scored moved seed swaps gap3 gap7 gap8 order')
    print(len(start),len(seen),best,tag,'/'.join(f'{i},{j}' for i,j in path) or '-',
          *(f'{float(v):.14e}' for v in gaps),','.join(map(str,ids)))

if __name__=='__main__':
    main()
