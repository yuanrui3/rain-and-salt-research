"""Write the original signed material response differences in fixed units."""
from lamp_cohort import HERE,sha256,endpoint,render,np

PLAN='cb8e8b37a1c2b7a64888b6e6afb9ad1984b7aca39fcd16a353d0faac109c4645'
D=2**60

def cells(seed):
    for t in (11,12):
        a,b=[endpoint(t,8,True,j)[3] for j in (0,1)]
        z=render(b,seed)[:,:12]-render(a,seed)[:,:12]
        assert not z[a==b].any()
        for i in np.flatnonzero((a>0)&(b>0)&(a!=b)):
            yield t,int(i),z[i]

def exact(x):
    p,q=float(x).as_integer_ratio()
    assert D%q==0
    return p*(D//q)

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'LampCohortReplayPlan.md').read_bytes()).hexdigest()==PLAN
    for seed in range(201):
        for t,i,z in cells(seed):
            print(seed,t,i,*map(exact,z))
