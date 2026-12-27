"""Rebuild all bank contributions using scalar predictions and explicit supports."""
from functools import lru_cache
from itertools import combinations
from math import dist,prod,floor,fsum
from anchor_action import scalar
from anchor_phase import GROUPS
from action_population import collect,LABELS


def audit(seed):
    @lru_cache(None)
    def value(m,s,i):
        return (i,*scalar(m,seed,s,i))

    @lru_cache(None)
    def allowed(m,s,i):
        v = floor(value(m,s,i)[-1]*255+.5)
        return set(range(v-2,v+3))

    def change(m,s,i,k):
        return [y-x for x,y in zip(value(m,s,i),value(m,s,k),strict=True)]

    def effects(m,s,i):
        return [change(m,s,i,k) for k in (i+min(8,16-i),i-(i+1)//2,i-min(4,i),0)]

    sizes,ref = collect(seed)
    edges = sorted({tuple(sorted(e)) for group in GROUPS for e in combinations(group,2)})
    counts = [0]*5
    cells = [[[[] for _ in LABELS] for m in range(2)] for g in range(5)]
    modes = ('neural','reference')
    for a,b in edges:
        cal = [prod(len(allowed(m,a,k)&allowed(m,b,k)) for k in (5,13)) for m in modes]
        for i in range(17):
            for j in (i+1,i-1):
                if not 0<=j<=16:
                    continue
                p,q = [z*len(allowed(m,a,i)&allowed(m,b,j)) for m,z in zip(modes,cal,strict=True)]
                g = 0 if p==q==0 else 1 if not p else 2 if not q else 3 if p==q else 4
                counts[g] += 1
                if g==0:
                    continue
                for side,(m,h) in enumerate(zip(modes,(p,q),strict=True)):
                    row = cells[g][side]
                    row[0].append(h)
                    for k,(x,y) in enumerate(zip(effects(m,a,i),effects(m,b,j),strict=True)):
                        assert x[0]-y[0]==effects(modes[1-side],a,i)[k][0]-effects(modes[1-side],b,j)[k][0]
                        for c,sl in enumerate((slice(0,1),slice(4,5),slice(1,4))):
                            mid = [(u+v)/2 for u,v in zip(x[sl],y[sl],strict=True)]
                            row[1+3*k+c].append(h*(dist(x[sl],mid)**2+dist(y[sl],mid)**2))
    assert counts==sizes.tolist()
    for g in range(5):
        for side in range(2):
            for k,col in enumerate(cells[g][side]):
                actual = fsum(col)/250
                expected = ref[g,side,k]
                assert abs(expected-actual)<=max(1e-24,1e-12*max(expected,actual)),(g,side,k,expected,actual)


if __name__=='__main__':
    for seed in (142,251):
        audit(seed)
