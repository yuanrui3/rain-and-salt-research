"""Reconstruct seed errors and verify the lower bound from endpoint vectors."""
from fractions import Fraction as Q
from schedule_cross_triple import HERE,PLAN,sha256,np
from schedule_proxy import capture,view,S

assert __debug__ and sha256((HERE/'ScheduleCrossTriplePlan.md').read_bytes()).hexdigest()==PLAN
assert (HERE/'schedule-cross-triple.txt').read_text().splitlines()==['passing 0','excluded channels135']
ref,data=capture()
gate=S.smooth((S.packed(ref)[...,0]/255-.04)/.90)
goal=view(ref,target=True)
def scores(arm):
    raw=view(data[arm],np.tile(gate,(1,2)))
    out=[]
    for j in [1,2]:
        e=raw[j]-np.tile(goal[j],(1,2,1,1))
        diff=e[:,::2]-e[:,1::2]
        out.append(np.linalg.norm(diff,axis=-1).mean(axis=-1))
    return np.stack(out,axis=-1)

names=['history','schedule','both']
base=scores('coarse')
values=[scores(name) for name in names]
rows=(HERE/'schedule-cross-witness.txt').read_text().splitlines()[1:]
seen=[]
for line in rows:
    group,_,_,late,*rest=line.split()
    if 'endpoint' in group:
        continue
    seen.append(group)
    pick=np.isin(np.arange(164),list(map(int,late.split(',')))).astype(int)
    gaps=[(v-base)[np.arange(164),pick].mean(axis=0) for v in values]
    for name,gap in zip(names,gaps):
        if name in group.split(','):
            assert max(gap)<-1e-9
        else:
            assert max(gap)>-1e-9
assert seen==['history,schedule','history,both','schedule,both']
def normal_total(i,j):
    return sum(Q(float(v[i,j,1])) for v in values)-3*Q(float(base[i,j,1]))
bound=sum(min(normal_total(i,0),normal_total(i,1)) for i in range(164))/(164*3)
assert bound>0
assert f'{float(bound)*1e6:+.6f} millionths' in (HERE/'ScheduleCrossTriple.md').read_text()
