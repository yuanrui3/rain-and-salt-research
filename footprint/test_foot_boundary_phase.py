"""Reverse traversal, independent integer film and scalar reductions."""
from test_foot_boundary import oracle,HERE,evaluate,NET,fsum,dist
from statistics import mean
from collections import defaultdict

def sign(x):
    return int(x>1e-12)-int(x< -1e-12)

def observe(t,seed):
    coords=[(x,y) for y in range(6,-7,-1) for x in range(8,-9,-1)]
    keep={pt:[oracle(*pt,t,True,f)/32 for f in (0,1)] for pt in coords}
    keep={pt:v for pt,v in keep.items() if min(v)>0}
    uv=[[(x+8.5)/17,(y+6.5)/13] for x,y in keep]
    a,b=[evaluate(uv,v,seed,1.,NET) for v in zip(*keep.values())]
    return {pt:(abs(float(p[3])-float(q[3])),dist(p[:3],q[:3])) for pt,p,q in zip(keep,a,b,strict=True)}

assert __debug__
rows=iter((HERE/'foot-boundary-phase.txt').read_text().splitlines()[1:])
known={r[2]:r for r in map(str.split,(HERE/'foot-boundary-cohort.txt').read_text().splitlines()) if r[:2]==['11','12']}
out=defaultdict(list)
for seed in range(201):
    a,b=observe(11,seed),observe(12,seed)
    assert len(a)==110 and len(b)==56 and b.keys()<a.keys()
    for j,name in enumerate(('rough','normal')):
        row=next(rows).split()
        assert row[:2]==[str(seed),name]
        d=[b[k][j]-a[k][j] for k in b]
        observed=fsum(x[j] for x in b.values())/56-fsum(x[j] for x in a.values())/110
        within=mean(d)
        for v,z in zip((observed,within),row[2:4],strict=True):
            assert abs(v-float(z))<1e-12 and sign(v)==sign(float(z))
        signs=list(map(sign,d))
        assert [signs.count(i) for i in (1,-1,0)]==list(map(int,row[4:]))
        if seed==100:
            prior=known[name]
            assert abs(observed-float(prior[4]))<1e-12 and abs(within-float(prior[6]))<1e-12
            assert row[4:]==prior[7:10]
        else:
            out[name].append((observed,within,signs.count(1)))

assert next(rows,None) is None
for name,values in out.items():
    pos=[n for x,y,n in values if sign(x)==1 and sign(y)==-1]
    neg=sum(sign(x)==-1 and sign(y)==1 for x,y,n in values)
    assert len(values)==200
    print(name,len(pos),neg,pos.count(0))
    for v in list(zip(*values))[:2]:
        print(f'{min(v):+.8f}',f'{max(v):+.8f}')
