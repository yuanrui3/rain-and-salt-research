"""Audit all 220 triples using previously certified individual costs."""
from weather_join_budget import HERE,PLAN,sha256,data,FIELDS,METHODS,integers,edges,Q,np,combinations
from weather_join_links import moved,paid,linear
from test_weather_join_storm import decode,verify,total
assert __debug__ and sha256((HERE/'WeatherJoinBudgetPlan.md').read_bytes()).hexdigest()==PLAN
def records():
    capture=data()
    unit,(a,b,_)=integers([edges(capture[m][0][...,:3]) for m in METHODS])
    return capture,unit,b-a

def parse(s):
    return [[int(i,16) for i in part] for part in s.split('.')]

def main():
    capture,unit,z=records()
    rows=[l.split() for l in (HERE/'weather-join-budget.txt').read_text().splitlines()]
    orders=decode(next(s for s in (HERE/'weather-join-storm.txt').read_text().splitlines() if s.startswith('normal gap_min ')).split()[-1])
    verify(z,orders,1)
    active=[i for i,t in enumerate(z) if np.any(t+t[-1,-1]!=t[:,-1:]+t[-1:,:])]
    wins=[]
    for g in combinations(active,3):
        if sum(t[range(16),orders[i]].sum() if i in g else t.trace() for i,t in enumerate(z))<0:
            wins.append(g)
    assert len(wins)==10
    for group,row in zip(wins,rows[1:-3],strict=True):
        assert row[0]==','.join(map(str,group))
        low,high=map(int,row[1:3])
        p,v=map(Q,row[3:5])
        opt,win=map(parse,row[5:])
        assert len(opt)==len(win)==3 and all(sorted(a)==list(range(16)) for a in win)
        other=sum(t.trace() for i,t in enumerate(z) if i not in group)
        terms=z[list(group)]
        verify(paid(terms,p*unit),opt,1)
        assert v==Q(total(terms,opt)+other,unit)+p*moved(opt)
        assert p*(low-1)<=v<p*low and low<=high==moved(win)
        assert total(terms,win)+other<0
    best=min(rows[1:-3],key=lambda r:int(r[2]))
    assert rows[-3]==['summary','10',str(min(int(r[1]) for r in rows[1:-3])),best[2],best[0]]
    full=np.tile(np.arange(16),(164,1))
    full[list(map(int,best[0].split(',')))]=parse(best[-1])
    for j,sel in enumerate(FIELDS.values()):
        values=[]
        for name in METHODS[:2]:
            f,y=capture[name]
            e=(f-y)[...,sel]
            d=e[:,::2]-e[:,1::2][np.arange(164)[:,None,None],np.arange(2)[None,:,None],full[:,None,:]]
            values.append(np.sqrt(np.mean(np.sum((d[:,1]-d[:,0])**2,axis=-1))))
        np.testing.assert_allclose([*values,100*(values[1]/values[0]-1)],list(map(float,rows[j-2][1:])),atol=1e-12,rtol=0)

if __name__=='__main__':
    main()
