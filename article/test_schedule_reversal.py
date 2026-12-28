"""Directly average retained endpoint residual scores and audit all omissions."""
from contextlib import redirect_stdout
from io import StringIO
from schedule_reversal import HERE,PLAN,sha256,np
from schedule_proxy import capture,view,S,replay

assert __debug__ and sha256((HERE/'ScheduleReversalPlan.md').read_bytes()).hexdigest()==PLAN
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

z=np.stack(list(x.values()),axis=-1)
assert list(x)==[n+s for n in ('endpoint','history','schedule','both') for s in ('_r','_n')]
z=z[:,:,2:]
record=rows('schedule-reversal.txt')
seeds={r[0]:list(map(int,r[3].split(','))) for r in rows('schedule-cross-witness.txt')}
for label,groups in [('pair',np.arange(164)),('fold',fold)]:
    failures=set()
    wins=0
    missing=0
    for i in np.unique(groups):
        keep=groups!=i
        gap=z[keep,:,1::2].mean(axis=-1).min(axis=1).mean()
        assert abs(gap+1e-9)>1e-14
        if gap>=-1e-9:
            continue
        tag=label+str(i)
        failures.add(tag)
        row,=[r for r in record if r[0]==tag]
        if row[1]=='open':
            missing+=1
            continue
        assert row[1]=='win'
        _,_,source,switch,late,*gaps=row
        ids=list(map(int,late.split(',')))
        assert ids==sorted(set(ids)) and keep[ids].all()
        bits=np.isin(np.arange(164),ids).astype(int)
        if source in seeds:
            original=np.isin(np.arange(164),seeds[source]).astype(int)
        else:
            cols=[1,3,5] if source=='normal' else list(map(int,source[1:]))
            score=z[:,:,cols].sum(axis=-1)
            original=score.argmin(axis=1)
        if switch!='-':
            assert keep[int(switch)]
            original[int(switch)]^=1
        assert np.array_equal(bits[keep],original[keep])
        actual=z[np.arange(164),bits][keep].mean(axis=0)
        np.testing.assert_allclose(actual,list(map(float,gaps)),rtol=0,atol=1e-14)
        assert max(actual)<-1e-9
        wins+=1
    assert {r[0] for r in record if r[0].startswith(label) and r[0]!=label}==failures
    assert [label,str(wins),str(len(np.unique(groups))-len(failures)),str(missing)] in record
