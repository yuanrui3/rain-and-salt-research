"""Independent per-history keys, grouped regret and direct policy replay."""
from collections import defaultdict
from fractions import Fraction as F
from schedule_alias import HERE,PLAN,sha256,cases,keys,classify,search,NAMES,RULES,np
from schedule_proxy import capture,S,score,view

assert __debug__ and sha256((HERE/'ScheduleAliasPlan.md').read_bytes()).hexdigest()==PLAN
assert search([[(0,4),(4,0)],[(0,4),(4,0)]],5)[0]=='frontier'
assert search([[(0,4),(4,0)],[(0,4),(4,0)]],4)==('empty',None)
toy = np.array([[[0,1],[1,0]],[[1,0],[0,1]]],object)
assert classify([[0],[0]],toy,1)[2:4]==[1,1]
assert classify([[0],[1]],toy,1)[2:4]==[0,0]
ref,data = capture()
target = view(ref,target=True)
gate = S.smooth((S.packed(ref)[...,0]/255-.04)/.90)
archive = (HERE.parent/'penalties'/'weather.txt').read_text().splitlines()
means = {(r[1],r[2]):np.array([float(r[j]) for j in (6,8,10)]) for r in map(str.split,archive)
         if r[0]=='errors' and r[1] in data}
rows = (HERE/'schedule-alias.txt').read_text().splitlines()
assert len(rows)==62
prior = (HERE/'schedule-oracle-joint.txt').read_text().splitlines()
for fi,(name,d,base,gaps,scale) in enumerate(cases()):
    def replay(policy):
        flag = np.tile(np.array(policy,bool)[:,None],(1,2))
        return [score(data[m],flag,target,gate) for m in (name,'coarse')]
    for t,rule in enumerate(['early','late']):
        a,b = replay([t]*164)
        for v,arm in [(a,name),(b,'coarse')]:
            np.testing.assert_allclose(v.mean(axis=0),means[arm,rule],rtol=0,atol=1e-9)
        np.testing.assert_allclose(a-b,np.asarray(gaps[:,t,[0,2,3]]/scale,float),rtol=0,atol=1e-12)
    labels = keys(d,base)
    fitted = S.packed(data[name])[...,2]
    raw = S.packed(data['coarse'])[...,2]
    choices = []
    for i,(u,v) in enumerate(zip(fitted,raw,strict=True)):
        signed = tuple(int(x)-int(y) for x,y in zip(u,v))
        absolute = tuple(map(abs,signed))
        a,b = sum(absolute[:2]),sum(absolute[2:])
        sign = int(b>a)-int(a>b)
        for g,key in zip(labels,[(sign,),(a,b),absolute,signed,signed+tuple(v),(i,)],strict=True):
            assert tuple(g[i])==key
        choices.append((a,b,absolute[0]>absolute[2],absolute[1]>absolute[3]))
    for j,rule in enumerate(RULES):
        r = rows[1+4*fi+j].split()
        p = [[a>b,a<b,False,True][j] for a,b,_,_ in choices]
        assert r[:2]==[name,rule]
        assert list(map(int,r[2:5]))==[sum(a==b for a,b,_,_ in choices),sum(p),
                   sum(x!=z or y!=z for (_,_,x,y),z in zip(choices,p))]
        a,b = replay(p)
        delta = (a-b).mean(axis=0)
        np.testing.assert_allclose(list(map(float,r[5:8])),delta,atol=1e-14,rtol=0)
        assert int(r[8])==int(max(delta[1:]) < -1e-9)
    old = None
    for j,tag in enumerate(NAMES):
        r = rows[26+fi*6+j].split()
        assert r[:2]==[name,tag]
        groups = defaultdict(list)
        for i,k in enumerate(labels[j]):
            groups[tuple(k)].append(i)
        parts = list(groups.values())
        if j:
            assert all(len({tuple(labels[j-1][i]) for i in g})==1 for g in parts)
        assert list(map(int,r[2:4]))==[len(parts),sum(len(g)==1 for g in parts)]
        minima = []
        for channel in range(2):
            pairs = gaps[:,:,channel+2]
            delta = [v-u for u,v in pairs]
            regrets = [min(sum(max(0,s*delta[i]) for i in g) for s in [-1,1]) for g in parts]
            m = F(sum(map(min,pairs))+sum(regrets),164*scale)
            minima.append(m)
            assert sum(v>0 for v in regrets)==int(r[4+channel])
            assert abs(m-F(r[6+channel]))<F(1,10**14)
            assert abs(F(sum(regrets),164*scale)-F(r[8+channel]))<F(1,10**14)
        assert old is None or all(x<=y for x,y in zip(minima,old))
        old = minima
        if r[10]=='bound':
            assert max(minima)>=-F(1,10**9) and r[11]=='-'
        else:
            assert r[10] in ('rough','normal','frontier')
            late = [] if r[11]=='-' else list(map(int,r[11].split(',')))
            assert sorted(set(late))==late and set(late)<=set(range(164))
            assert all(len({i in late for i in g})==1 for g in parts)
            a,b = replay([i in late for i in range(164)])
            assert max((a-b).mean(axis=0)[1:]) < -1e-9
    joint, = [s.split() for s in prior if s.startswith(name+' pair ')]
    assert (r[10]!='bound')==(max(map(float,joint[2:4])) < -1e-9)
