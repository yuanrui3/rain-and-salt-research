"""Verify each exclusion by disjoint integer intervals and fresh channel sums."""
from schedule_branch import HERE,PLAN,sha256,search,inputs,np
from schedule_oracle import replay,errors

assert __debug__ and sha256((HERE/'ScheduleBranchPlan.md').read_bytes()).hexdigest()==PLAN
raw={arm:errors(q,ref,fine) for arm,q,ref,fine in replay.record()[2]
     if arm in ['history','schedule','both','coarse']}
def channel(i,b,k):
    arm=['history','schedule','both'][k//2]
    idx=(2+k%2,i,b)
    def integer(a):
        p,q=float(raw[a][idx]).as_integer_ratio()
        assert unit%q==0
        return p*(unit//q)
    return integer(arm)-integer('coarse')

x,unit=inputs()
cost=[[[channel(i,b,k) for k in range(6)] for b in [0,1]] for i in range(164)]
assert np.array_equal(x,cost)

def verify(omit,line):
    active={i for i,(a,b) in enumerate(cost) if i!=omit and a!=b}
    length=len(active)
    intervals=[]
    cache={}
    fixed=None
    def check(order,path,mask):
        nonlocal fixed
        if fixed is None:
            assert len(order)==length and set(order)==active
            fixed=tuple(order)
        assert tuple(order)==fixed and 1<=mask<=63 and len(path)<=length
        if mask not in cache:
            channels=[j for j in range(6) if (mask>>j)&1]
            def entry(i,b):
                return sum(cost[i][b][c] for c in channels)
            total=sum(min(entry(i,0),entry(i,1)) for i in range(164) if i!=omit)
            pairs=[(entry(i,0),entry(i,1)) for i in order]
            cache[mask]=(total,[(a-min(a,b),b-min(a,b)) for a,b in pairs])
        total,extra=cache[mask]
        lower=total+sum(pair[bit] for pair,bit in zip(extra,path))
        assert lower*10**9>=-163*unit*mask.bit_count()
        start=0
        for b in path:
            assert b in (0,1)
            start=start*2+b
        size=1<<(length-len(path))
        intervals.append((start*size,(start+1)*size))
    result=search(x,unit,omit,check)
    assert result==['excluded',2*len(intervals)-1,len(intervals),length]
    assert line==list(map(str,[omit,*result]))
    cursor=0
    for lo,hi in sorted(intervals):
        assert lo==cursor and hi>lo
        cursor=hi
    assert cursor==2**length

opens=[int(r.split()[0]) for r in (HERE/'schedule-resolve.txt').read_text().splitlines() if ' open ' in r]
assert len(opens)==6
for omit,line in zip(opens,(HERE/'schedule-branch.txt').read_text().splitlines()[1:],strict=True):
    verify(omit,line.split())
