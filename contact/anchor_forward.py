"""Fixed-list phase extension with no subset search."""
from statistics import median
from itertools import product
import numpy as np
from anchor_phase import phase_codes,conflicts,EDGES,LEVELS,COLORS

ANCHORS = {'neural':(6,8,9,10,16),'reference':(6,8,10,15)}
UNION = tuple(sorted(set().union(*ANCHORS.values())))


def transcript(q,edge,levels):
    a,b = EDGES[edge]
    i,j = next((u,v) for u,v in product(LEVELS,repeat=2) if u!=v and abs(q[a,u]-q[b,v])<=2)
    x,y = q[a,[*levels,i]],q[b,[*levels,j]]
    z = (x+y)//2
    assert np.all(abs(z-x)<=1) and np.all(abs(z-y)<=1)
    return [a,b,i,j,*x,*y,*z]


def main():
    assert all(COLORS[a]!=COLORS[b] for a,b in EDGES)
    print('mode phase path_difference same_site edges baseline specific union all')
    for mode,chosen in ANCHORS.items():
        rules = dict(baseline=(5,13),specific=chosen,union=UNION,all=tuple(LEVELS))
        counts = {k:[] for k in rules}
        first = {}
        local = []
        for seed in range(133,261):
            q,diff = phase_codes(mode,seed)
            self_fail,edges,sep = conflicts(q)
            local.append(int(self_fail.sum()))
            left = {}
            for name,levels in rules.items():
                left[name] = edges&~sep[:,levels].any(axis=1)
                counts[name].append(int(left[name].sum()))
                if name not in first and left[name].any():
                    first[name] = [seed,*transcript(q,np.flatnonzero(left[name])[0],levels)]
                if name not in first and local[-1]:
                    a = np.flatnonzero(self_fail)[0]
                    i,j = next((i,j) for i,j in product(LEVELS,repeat=2) if i<j and abs(q[a,i]-q[a,j])<=2)
                    first[name] = [seed,a,a,i,j,*q[a,[*levels,i]],*q[a,[*levels,j]],
                                   *q[a,list(levels)],(q[a,i]+q[a,j])//2]
            assert not (left['union']&~left['specific']).any()
            assert all(not (left['all']&~v).any() for v in left.values())
            print(mode,seed,diff,local[-1],edges.sum(),*(v[-1] for v in counts.values()))
        print('label',mode,local.count(0))
        for name,v in counts.items():
            passes = sum(x==y==0 for x,y in zip(local,v,strict=True))
            print('summary',mode,name,passes,median(v),max(v),133+v.index(max(v)))
            print('first',mode,name,*first.get(name,['none']))
        for a,b in [('specific','baseline'),('union','specific')]:
            d = np.subtract(counts[a],counts[b])
            print('paired',mode,a,b,(d<0).sum(),(d==0).sum(),(d>0).sum())


if __name__=='__main__':
    main()
