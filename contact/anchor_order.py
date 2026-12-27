"""Compare two fixed calibration orders under step-limited code errors."""
from itertools import product,combinations
from math import prod
import numpy as np
from anchor_phase import phase_codes,conflicts,EDGES
from anchor_bias import choices,solve
from test_anchor_phase import edge_sets

ASC = tuple(range(17))
def last(k):
    return tuple(x for x in ASC if x!=k)+(k,)


def pairs(mode,seed):
    q,diff = phase_codes(mode,seed)
    same,active,separate = conflicts(q)
    assert not same.any() and diff==0
    edges = [EDGES[i] for i in np.flatnonzero(active&~separate.any(axis=1))]
    check = [(a,b) for a,b,levels in edge_sets(q) if not levels]
    assert edges==check
    for a,b in edges:
        mask = abs(q[a,:,None]-q[b,None,:])<=2
        np.fill_diagonal(mask,False)
        ids = list(zip(*np.nonzero(mask),strict=True))
        assert ids==[(i,j) for i,j in product(ASC,repeat=2) if i!=j and abs(q[a,i]-q[b,j])<=2]
        for i,j in ids:
            yield (a,b,i,j),q[a,[*ASC,i]].tolist(),q[b,[*ASC,j]].tolist()


def audit(x,y,order):
    u = [x[k] for k in (*order,17)]
    v = [y[k] for k in (*order,17)]
    options = [choices(a,b) for a,b in zip(u,v,strict=True)]
    assert all(options)
    possible = solve(options,1)
    assert (solve(options,0) is not None)==(len({a-b for a,b in zip(u,v,strict=True)})==1)
    sets = [range(max(a,b)-1,min(a,b)+2) for a,b in zip(u,v,strict=True)]
    assert prod(map(len,sets))==prod(map(len,options))
    count = 0
    for z in product(*sets):
        if all(abs((z[i]-d[i])-(z[i-1]-d[i-1]))<=1 for i in range(1,18) for d in (u,v)):
            count += 1
    assert (possible is not None)==bool(count)
    final = any(max(abs(a-c),abs(b-d))<=1 for a,b in options[-2] for c,d in options[-1])
    assert final or count==0
    return count,int(final),possible


def main():
    modes = ('neural','reference')
    previous = [(m,s,key,x,y) for m in modes for s in range(100,261) for key,x,y in pairs(m,s)]
    assert len(previous)==3
    print('last neural251 reference142 reference251 final_only_survivors')
    for name,order in [('reverse',ASC[::-1])]+[(str(k),last(k)) for k in ASC]:
        scores = [audit(x,y,order) for _,_,_,x,y in previous]
        print(name,*(a for a,_,_ in scores),sum(b for _,b,_ in scores))
    for mode in modes:
        totals = []
        first = {}
        for seed in range(261,389):
            rows = list(pairs(mode,seed))
            counts = [0,0]
            for key,x,y in rows:
                for k,order in enumerate((ASC,last(8))):
                    n,_,result = audit(x,y,order)
                    if n:
                        counts[k] += 1
                        if k not in first:
                            left,right = zip(*result[2],strict=True)
                            obs = [x[h]+e for h,e in zip((*order,17),left,strict=True)]
                            assert obs==[y[h]+e for h,e in zip((*order,17),right,strict=True)]
                            first[k] = [seed,*key,*left,*right,*obs]
            print(mode,seed,0,len(rows),*counts)
            totals.append([len(rows),*counts])
        t = np.array(totals)
        d = t[:,2]-t[:,1]
        print('total',mode,*t.sum(axis=0),(d<0).sum(),(d==0).sum(),(d>0).sum())
        for k in (0,1):
            print('first',mode,k,*first.get(k,['none']))


if __name__=='__main__':
    main()
