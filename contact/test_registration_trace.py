"""Check full-history permutation and score independently at every timestamp."""
from registration_trace import HERE,PLAN,sha256,c,np,prepare,combine,TIMES,limited
from test_registration_radius import check,d

assert __debug__ and sha256((HERE/'RegistrationTracePlan.md').read_bytes()).hexdigest()==PLAN
table=c.trial.fit(*c.trial.training())
bins,costs=prepare(table)
def audit(ids,record):
    assert sorted(ids)==list(range(221)) and max(d(i,j) for i,j in enumerate(ids))==1
    assert sum(i!=j for i,j in enumerate(ids))==int(record[1])
    actual={}
    for t in c.TIMES:
        states,target=c.ref.oracle(t)
        assert np.array_equal(states,states[:,ids])
        def error(name):
            raw=c.render(states,name,table)
            residual=raw-target
            c.close(c.distances(residual[1]).mean(axis=0),c.distances(residual[1,ids]).mean(axis=0))
            diff=(raw[1,ids]-raw[0])-(target[1,ids]-target[0])
            return np.linalg.norm(diff[:,:3],axis=-1).mean()
        actual[t]=error('table')-error('neural')
    c.close(list(actual.values()),list(map(float,record[3:-1])))
    assert sum(actual[t]>1e-12 for t in TIMES)==int(record[2])
    return actual

if __name__=='__main__':
    lines=(HERE/'registration-trace.txt').read_text().splitlines()[1:]
    for name,line in zip((*TIMES,'mean'),lines,strict=True):
        record=line.split()
        assert record[0]==str(name)
        times=TIMES if name=='mean' else (name,)
        best,_=limited(bins,list(combine(costs,times)),1,check)
        actual=audit(list(map(int,record[-1].split(','))),record)
        c.close(float(best),sum(actual[t] for t in times)/len(times))
        assert best>1e-12 and int(record[2])<3
