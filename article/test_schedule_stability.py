"""Directly average retained endpoint residual scores and audit all omissions."""
from contextlib import redirect_stdout
from io import StringIO
from schedule_stability import HERE,PLAN,sha256,np
from schedule_proxy import capture,view,S,replay

assert __debug__ and sha256((HERE/'ScheduleStabilityPlan.md').read_bytes()).hexdigest()==PLAN
with redirect_stdout(StringIO()):
    fold=replay.study.inputs()[1]
assert list(np.bincount(fold))==[45,42,39,38]
ref,data=capture()
gate=S.smooth((S.packed(ref)[...,0]/255-.04)/.90)
goal=view(ref,target=True)
def scores(name):
    raw=view(data[name],np.tile(gate,(1,2)))
    for k in [1,2]:
        d=raw[k]-np.tile(goal[k],(1,2,1,1))
        yield np.linalg.norm(d[:,0::2]-d[:,1::2],axis=-1).mean(axis=-1)

base=list(scores('coarse'))
x={n+'_'+s:v-base[j] for n in ['endpoint','history','schedule','both']
   for j,(v,s) in enumerate(zip(scores(n),'rn'))}
def rows(name):
    return [r.split() for r in (HERE/name).read_text().splitlines()[1:]]

weights={g:(a,b,t) for g,a,b,t,_,status,_ in rows('schedule-cross.txt')[:-1] if status=='excluded'}
late={r[0]:list(map(int,r[3].split(','))) for r in rows('schedule-cross-witness.txt')}
report=rows('schedule-stability.txt')
passed=[]
assert len(report)==8 and {r[0] for r in report[:-1]}==set(weights)|set(late)|{'history,schedule,both'}
for group,kind,full,n,ids,worst,value,count,*parts in report[:-1]:
    if group in late:
        z=np.stack([np.where(np.isin(np.arange(164),late[group]),v[:,1],v[:,0])
                    for key,v in x.items() if key[:-2] in group.split(',')])
        assert kind=='witness'
    else:
        if group in weights:
            a,b,t=weights[group]
            p,q=map(int,t.split('/'))
            costs=x[a]*(p/q)+x[b]*((q-p)/q)
        else:
            costs=np.mean([x[n+'_n'] for n in group.split(',')],axis=0)
        z=costs.min(axis=1)[None,:]
        assert kind=='bound'
    def score(keep):
        return z[:,keep].mean(axis=1).max()
    single=np.array([score(np.arange(164)!=i) for i in range(164)])
    grouped=np.array([score(fold!=i) for i in range(4)])
    index=(single.argmin() if kind=='bound' else single.argmax())
    assert index==int(worst)
    np.testing.assert_allclose([score(slice(None)),single[index],*grouped],
                               list(map(float,[full,value,*parts])),atol=1e-14,rtol=0)
    values=np.r_[single,grouped]
    assert min(abs(values+1e-9))>1e-14
    ok=(values < -1e-9)==(kind=='witness')
    bad=np.flatnonzero(~ok[:164])
    assert len(bad)==int(n) and (','.join(map(str,bad)) or '-')==ids
    assert sum(ok[164:])==int(count)
    passed.append(ok)
joint=np.all(passed,axis=0)
assert report[-1]==['joint',str(sum(joint[:164])),str(sum(joint[164:]))]
