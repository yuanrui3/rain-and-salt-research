"""Exact two-world action risk with effect-space checks."""
from fractions import Fraction as F
from itertools import combinations,product
from math import dist,fsum,isclose
from collections import Counter
from gap_odds import states,link,compose,PRIORS
from gap_likelihood import options,prob
from test_anchor_action import cases,independent,HERE,ACTIONS

CHANNELS = ('level','roughness','normal')


def close(x,y):
    return isclose(x,y,rel_tol=1e-12,abs_tol=1e-24)


def grouped(x,y,d,r):
    if d==2:
        count = 1
        for a,b in zip(x,y,strict=True):
            count *= max(0,3-abs(a-b))
        mass = F(count,3**len(x))
        return min(r,1-r)*mass,r*(1-r)*mass
    local = [states(a,b) for a,b in zip(x,y,strict=True)]
    tab = {(s,s,0):(1,1) for s in local[0]}
    for a,b in zip(local[:-1],local[1:],strict=True):
        tab = compose(tab,link(a,b))
    hard = soft = F(0)
    for (_,_,k),(weight,_) in tab.items():
        p = F(weight,3*6**(len(x)-1))
        u,v = r*p,(1-r)*p*F(3,2)**k
        hard += min(u,v)
        soft += u*v/(u+v)
    return hard,soft


def loss(a,b,masses):
    direct = [[],[]]
    for (u,v),n in masses.items():
        post = float(u/(u+v))
        mean = [post*i+(1-post)*j for i,j in zip(a,b,strict=True)]
        for idx,z in enumerate((a if u>=v else b,mean)):
            direct[idx].append(n*(float(u)*dist(a,z)**2+float(v)*dist(b,z)**2))
    return list(map(fsum,direct))


def main():
    archive = iter(line.split() for line in (HERE/'anchor-action-v2.txt').read_text().splitlines()
                   if line.startswith(('case ','effect ')))
    bank = []
    for mode in ('neural','reference'):
        for seed,s,t,i,j,q in cases(mode):
            rec = next(archive)
            assert rec[1]==mode and int(rec[2])==seed and list(map(int,rec[4:7]))==[s,t,i]
            assert int(rec[7])==j
            x = q[s].tolist()+[int(q[s,i])]
            y = q[t].tolist()+[int(q[t,j])]
            effects = {}
            for k,(a,b) in enumerate(zip(independent(mode,seed,s,i),independent(mode,seed,t,j),strict=True)):
                row = next(archive)
                assert row[:2]==['effect',str(k)]
                for ch,sub,expected in zip(CHANNELS,[slice(0,1),slice(4,5),slice(1,4)],row[2:5],strict=True):
                    assert abs(dist(a[sub],b[sub])-abs(float(expected)))<=1e-12
                    effects[ACTIONS[k],ch] = a[sub],b[sub]
            bank.append((mode+str(seed),x,y,effects))
    assert not list(archive) and len(bank)==3
    counts = {ch:Counter() for ch in CHANNELS}
    first = {}
    for r,d in product(PRIORS,(2,1)):
        results = {}
        for name,x,y,effects in bank:
            masses = Counter()
            for z in product(*(options(a,b,False) for a,b in zip(x,y,strict=True))):
                u,v = r*prob(x,z,d),(1-r)*prob(y,z,d)
                if u and v:
                    masses[u,v] += 1
            h,s = grouped(x,y,d,r)
            assert h==sum(n*min(u,v) for (u,v),n in masses.items())
            assert s==sum(n*u*v/(u+v) for (u,v),n in masses.items())
            assert h/2<=s<=h
            if d==2 and r==F(1,2):
                assert h==2*s
            print('factor',r,d,name,h,s)
            for key,(a,b) in effects.items():
                scores = [float(f)*dist(a,b)**2 for f in (h,s)]
                assert all(close(i,j) for i,j in zip(scores,loss(a,b,masses),strict=True))
                print('loss',r,d,name,*key,*(f'{v:.12e}' for v in scores))
                results.setdefault(key,[]).append((name,h,scores[1]))
        for (action,ch),rows in results.items():
            for (a,h,x),(b,g,y) in combinations(rows,2):
                label = ('classification_tie' if h==g else 'loss_tie' if close(x,y)
                         else 'reverse' if (h<g)!=(x<y) else 'agree')
                counts[ch][label] += 1
                if label=='reverse':
                    first.setdefault(ch,(r,d,action,ch,a,b,h,g,f'{x:.12e}',f'{y:.12e}'))
    for ch,row in counts.items():
        assert sum(row.values())==48
        print('counts',ch,*[row[k] for k in ('classification_tie','loss_tie','reverse','agree')])
    for record in first.values():
        print('first',*record)


if __name__=='__main__':
    main()
