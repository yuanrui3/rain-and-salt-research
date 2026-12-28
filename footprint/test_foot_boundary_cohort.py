"""Rebuild individual observations from integer film, using scalar queries."""
from test_foot_boundary import oracle,evaluate,NET,HERE,TIMES,dist,fsum,redirect_stdout,StringIO
from foot_boundary_cohort import main
from statistics import mean

def points(t):
    out={}
    for i in range(221):
        x,y=divmod(i,13)
        doses=[oracle(x-8,y-6,t,True,k) for k in (0,1)]
        if min(doses)>0:
            a,b=[evaluate([[(x+.5)/17,(y+.5)/13]],v/32,100,True,NET)[0] for v in doses]
            out[i]=(abs(float(a[3])-float(b[3])),dist(a[:3],b[:3]))
    return out

assert __debug__
with redirect_stdout(StringIO()) as text:
    main()
assert text.getvalue()==(HERE/'foot-boundary-cohort.txt').read_text()
rows=iter(text.getvalue().splitlines()[1:])
all_points={t:points(t) for t in TIMES}
for t,u in zip(TIMES,TIMES[1:]):
    a,b=all_points[t],all_points[u]
    assert b.keys()<=a.keys()
    for j,label in enumerate(('rough','normal')):
        row=next(rows).split()
        assert row[:4]==[str(t),str(u),label,str(len(b))]
        if not b:
            assert row[4:]==['NA']*7
            continue
        changes=[b[i][j]-a[i][j] for i in b]
        lost=[a[i][j] for i in a if i not in b]
        selection=(mean(a[i][j] for i in b)*len(lost)-fsum(lost))/len(a)
        observed=mean(v[j] for v in b.values())-mean(v[j] for v in a.values())
        within=mean(changes)
        for x,y in zip(row[4:7],(observed,selection,within),strict=True):
            assert abs(float(x)-y)<=1e-12
        def sign(v):
            return int(v>1e-12)-int(v< -1e-12)
        signs=list(map(sign,changes))
        assert list(map(int,row[7:]))==[signs.count(k) for k in (1,-1,0)]+[int(sign(observed)*sign(within)==-1)]
assert next(rows,None) is None
