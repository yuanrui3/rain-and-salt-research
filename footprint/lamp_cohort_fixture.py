"""Frozen per-lamp differences for exact vertex tests only."""
from functools import lru_cache
from lamp_cohort_export import HERE,sha256,PLAN,D,cells,np,exact

DIGEST='be05e836856d672440e02d967d51545bba90b39e6d0543f51fd0ed0c3ad11d9a'

@lru_cache(maxsize=1)
def saved():
    assert __debug__ and sha256((HERE/'LampCohortReplayPlan.md').read_bytes()).hexdigest()==PLAN
    raw=(HERE/'lamp-cohort-inputs.txt').read_bytes()
    assert sha256(raw).hexdigest()==DIGEST
    table=np.zeros((201,2,221,12))
    for line,expected in zip(raw.splitlines(),((s,t,i) for s in range(201) for t,i,_ in cells(s)),strict=True):
        seed,t,i,*v=map(int,line.split())
        assert (seed,t,i)==expected and len(v)==12
        table[seed,t-11,i]=np.array(v,dtype=float)/D
        assert list(map(exact,table[seed,t-11,i]))==v
    table.flags.writeable=False
    return table

def source(seed):
    data=saved()[seed]
    keys=[(t,i) for t,i,_ in cells(seed)]
    later={i for t,i in keys if t==12}
    assert len(keys)==65 and len(later)==24
    coeff=[(110,-110) if t==12 else (-56,110 if i in later else 0) for t,i in keys]
    return np.array([data[t-11,i] for t,i in keys]),np.array(coeff)
