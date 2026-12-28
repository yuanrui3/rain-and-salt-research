"""Directly average retained endpoint residual scores and audit all omissions."""
from contextlib import redirect_stdout
from io import StringIO
from schedule_resolve import HERE,PLAN,sha256,np
from schedule_proxy import capture,view,S,replay

assert __debug__ and sha256((HERE/'ScheduleResolvePlan.md').read_bytes()).hexdigest()==PLAN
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
from fractions import Fraction as Q
from math import gcd
from schedule_alias import cases
opens=[int(r[0][4:]) for r in rows('schedule-reversal.txt') if r[1]=='open']
assert len(opens)==11
exact=[[[Q(v,s) for _,_,_,g,s in list_cases for v in g[i,j,2:]] for j in (0,1)] for list_cases in [list(cases())[1:4]] for i in range(164)]
for omit,line in zip(opens,rows('schedule-resolve.txt'),strict=True):
    assert omit==int(line[0]) and 0<=int(line[2])<=256
    if line[1]=='open':
        continue
    w=list(map(int,line[3].split(',')))
    assert len(w)==6 and 2<=sum(w)<=16 and min(w)>=0 and gcd(*w)==1
    keep=np.arange(164)!=omit
    def score(vals):
        return sum(c*v for c,v in zip(w,vals))/sum(w)
    costs=[(score(a),score(b)) for a,b in exact]
    if line[1]=='excluded':
        bound=sum(min(row) for i,row in enumerate(costs) if i!=omit)/163
        assert bound>=Q(-1,10**9) and f'{float(bound):.12e}'==line[6]
        direct=(z[keep] @ np.array(w)/sum(w)).min(axis=1).mean()
        assert abs(direct-float(bound))<1e-14
        continue
    assert line[1]=='win'
    def parse(text):
        return [] if text=='-' else list(map(int,text.split(',')))
    flips,ids=map(parse,line[4:6])
    assert len(flips)<=2 and ids==sorted(set(ids)) and omit not in flips+ids
    bits=np.array([int(b<a) for a,b in costs])
    bits[flips]^=1
    bits[omit]=0
    assert list(np.flatnonzero(bits))==ids
    actual=z[np.arange(164),bits][keep].mean(axis=0)
    assert max(actual)<-1e-9
    np.testing.assert_allclose(actual,list(map(float,line[6:])),rtol=0,atol=1e-14)
