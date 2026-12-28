"""Check group policies from indices and solve the continuous tradeoff by exchange."""
from itertools import product
from math import fsum
from hashlib import sha256
import numpy as np
from schedule_oracle_joint import HERE,PLAN,collect,FITS,replay,keys,separate


def exchange(gaps):
    # Start with minimum roughness, then exchange roughness for
    # normal improvement in order of increasing cost per unit gain.
    rough = normal = 0.
    moves = []
    for pair in gaps:
        a,b = sorted(map(tuple,pair))
        rough += a[0]
        normal += a[1]
        if b[1]<a[1]:
            loss,gain = b[0]-a[0],a[1]-b[1]
            moves.append((loss/gain,loss,gain))
    for _,loss,gain in sorted(moves):
        if rough>=normal:
            break
        share = min(1.,(normal-rough)/(loss+gain))
        rough += loss*share
        normal -= gain*share
    return max(rough,normal)/len(gaps)


assert __debug__ and sha256((HERE/'ScheduleJointPlan.md').read_bytes()).hexdigest()==PLAN
toy = np.array([[[0.,2.],[2.,0.]]])
bound,p = separate(toy,np.ones(2))
assert exchange(toy)==bound==1 and p.tolist()==[0]
data = collect()
events = replay.study.obs.pond.generate('train')[1]
group = [(int(e[3,2]),int(e[1,3]<0)) for e in events[::2] if e[3,2] in [1440,1920,2400,2880,3360]]
assert group==keys() and len(set(group))==10
lines = iter((HERE/'schedule-oracle-joint.txt').read_text().splitlines()[1:])
den = np.array([fsum(v[:,0])/164 for v in data['coarse'][2:]])
for arm in FITS:
    d = (data[arm]-data['coarse'])[2:].transpose(1,2,0)
    bound = exchange(d/den)
    for rule in ('duration','strata','pair','rough','normal'):
        a,r,x,y,z,n,bits = next(lines).split()
        assert (a,r)==(arm,rule)
        if rule in ('duration','strata'):
            size = 5 if rule=='duration' else 10
            ids = np.array([(t//480-3)*(size//5)+(c if size==10 else 0) for t,c in group])
            wins = 0
            table = {}
            for policy in product([0,1],repeat=size):
                choice = np.array(policy)[ids]
                raw = d[np.arange(164),choice].mean(axis=0)
                wins += int(max(raw)<-1e-9)
                table[policy] = max(raw/den)
            assert int(n)==wins
            best = min(table,key=table.get)
            assert tuple(map(int,bits))==best
            chosen = np.array(best)[ids]
        else:
            assert abs(bound-float(n))<=1e-11
            late = [] if bits=='-' else list(map(int,bits.split(',')))
            assert sorted(set(late))==late and all(0<=t<164 for t in late)
            chosen = np.array([int(i in late) for i in range(164)])
            if rule!='pair':
                j = int(rule=='normal')
                assert all(t==int(row[1,j]<row[0,j]) for t,row in zip(chosen,d))
        values = [fsum(v[t,j] for v,t in zip(d,chosen))/164 for j in range(2)]
        np.testing.assert_allclose(values,[float(x),float(y)],atol=1e-14,rtol=0)
        score = max(values/den)
        assert abs(score-float(z))<=1e-11 and bound<=score+1e-11
        if rule=='pair':
            assert abs(score-bound)<1e-11
assert not list(lines)
