"""Enumerate surviving assignments backwards, retaining every completion."""
from weather_join_close import HERE,sha256,PLAN,GROUP,linear,paid,Q,product
from test_weather_join_budget import records
from test_weather_join_storm import verify

assert __debug__ and sha256((HERE/'WeatherJoinClosePlan.md').read_bytes()).hexdigest()==PLAN
_,unit,z=records()
rows=[s.split() for s in (HERE/'weather-join-budget.txt').read_text().splitlines()[1:-3]]
row,=[r for r in rows if int(r[1])<16]
assert row[:3]==['12,31,95','15','16']
price,intercept=map(Q,row[3:5])
a=paid(z[GROUP],price*unit)
orders,_,duals=linear(a)
verify(a,orders,1)
scale=unit*(price*unit).denominator
external=sum(Q(t.trace(),unit) for i,t in enumerate(z) if i not in GROUP)
assert external+sum(Q(sum(x)+sum(y),scale) for _,x,y in duals)==intercept
limit=15*price-intercept
report=(HERE/'weather-join-close.txt').read_text().splitlines()
assert report[0]==f'allowance {limit*scale}'
def enumerate_counts(i,x,y):
    choices={}
    for r in range(16):
        choices[r]=[]
        for col in range(16):
            diff=Q(z[i,r,col],unit)+(r!=col)*price-Q(x[r]+y[col],scale)
            assert diff>=0
            if diff<limit:
                choices[r].append((col,diff))
    rows=sorted(choices,key=lambda r:(len(choices[r]),r),reverse=True)
    def dfs(j,used,left,n):
        if j==16:
            yield n
            return
        r=rows[j]
        for col,v in choices[r]:
            if col not in used and v<left:
                yield from dfs(j+1,used|{col},left-v,n+(col!=r))
    return sum(map(len,choices.values())),set(dfs(0,set(),limit,0))

counts=[]
for i,(_,x,y),line in zip(GROUP,duals,report[1:-1],strict=True):
    n,s=enumerate_counts(i,x,y)
    assert line.split()[:2]==[str(i),str(n)]
    assert s==set(map(int,line.split()[-1].split(',')))
    counts.append(s)
assert counts==[{4,6,8},{4,6,8},{6}]
assert all(sum(k)!=15 for k in product(*counts)) and report[-1]=='excluded'
