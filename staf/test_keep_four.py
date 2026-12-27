"""Decision costs on the already examined six-light fixture."""
from itertools import combinations
from math import sqrt,isclose
import numpy as np
from lost_light import compare
from test_lost_light import L


def choices(i,factor):
    data = {j+1:v for j,k,v in compare(i,factor) if j is not None and k==3}
    assert len(data)==5
    y,p = map(min,zip(*data.values()))
    relative = {j:(a/y,b/p) for j,(a,b) in data.items()}
    costs = {j:(b,a,max(a,b)) for j,(a,b) in relative.items()}
    picks = [[j for j in data if costs[j][k]==opt] for k,opt in enumerate(map(min,zip(*costs.values())))]
    counts = [0]*5
    for (a,b),(c,d) in combinations(data.values(),2):
        if a==c:
            group = 4 if b==d else 2
        elif b==d:
            group = 3
        else:
            group = int((a-c)*(b-d)<0)
        counts[group] += 1
    return relative,picks,counts


def independent(i,factor,relative,picks):
    numeric = {}
    for kept in combinations([t for t in range(6) if t!=i],4):
        j, = set(range(6))-{i}-set(kept)
        m = L[list(kept)]/np.array([factor if k>=3 else 1 for k in kept])[:,None]
        q,r = np.linalg.qr(m,mode='reduced')
        v = np.linalg.solve(r.T,np.column_stack(([0.,1.,0.],L[i])))
        numeric[j+1] = np.linalg.norm(q @ v,axis=0)**2
    values = np.stack(list(numeric.values()))
    ratios = values/values.min(axis=0)
    for idx,j in enumerate(numeric):
        np.testing.assert_allclose(ratios[idx],list(map(float,relative[j])),rtol=1e-10,atol=1e-10)
    for col,selected in zip((ratios[:,1],ratios[:,0],ratios.max(axis=1)),picks):
        found = sorted(j for j,x in zip(numeric,col) if isclose(x,min(col),rel_tol=1e-10,abs_tol=1e-10))
        assert found==selected,(i,factor,found,selected)


def census():
    for factor in (1,10):
        print('factor',factor)
        totals = [0]*5
        disjoint = 0
        worst = [{},{},{}]
        for i in range(6):
            ratios,picks,counts = choices(i,factor)
            independent(i,factor,ratios,picks)
            print('target',i+1,'orders',*counts)
            assert sum(counts)==10
            totals = [a+b for a,b in zip(totals,counts)]
            disjoint += set(picks[0]).isdisjoint(picks[1])
            for k,selected in enumerate(picks):
                for j in selected:
                    a,b = ratios[j]
                    worst[k][i+1,j] = (a,b,max(a,b))[k]
                    print(('P','Y','balanced')[k],j,'%.7f %.7f'%(sqrt(a),sqrt(b)))
        assert sum(totals)==60
        print('totals',*totals,'disjoint',disjoint)
        for name,record in zip(('P','Y','balanced'),worst):
            peak = max(record.values())
            print(name,'worst %.7f'%sqrt(peak),[key for key in record if record[key]==peak])
        assert max(worst[2].values())<=min(max(w.values()) for w in worst[:2])


if __name__=='__main__':
    census()
