"""Score scalar responses from both possible sites for each observation class."""
from functools import lru_cache
from math import floor,prod,dist
from itertools import combinations
import numpy as np
from anchor_phase import GROUPS
from anchor_action import scalar
from action_target import check,score


def audit(seed):
    @lru_cache(None)
    def value(mode,s,i):
        return (i,*scalar(mode,seed,s,i))

    @lru_cache(None)
    def support(s,i):
        v = floor(value('reference',s,i)[4]*255+.5)
        return set(range(v-2,v+3))

    @lru_cache(None)
    def effects(mode,s,i):
        x = value(mode,s,i)
        return [[u-v for u,v in zip(value(mode,s,j),x,strict=True)]
                for j in (min(i+8,16),i//2,max(0,i-4),0)]

    edges = sorted({tuple(sorted(e)) for group in GROUPS for e in combinations(group,2)})
    sums = np.zeros((6,4,3))
    n = 0
    for a,b in edges:
        prefix = prod(len(support(a,k)&support(b,k)) for k in (5,13))
        for i in range(17):
            for j in (i-1,i+1):
                if not 0<=j<=16:
                    continue
                common = prefix*len(support(a,i)&support(b,j))
                n += 1
                for s,t,l,h in [(a,b,i,j),(b,a,j,i)]:
                    worlds = [effects(mode,site,level) for mode in ('reference','neural')
                              for site,level in ((s,l),(t,h))]
                    for k,group in enumerate(zip(*worlds,strict=True)):
                        for c,sl in enumerate((slice(0,1),slice(4,5),slice(1,4))):
                            x,y,u,v = [w[sl] for w in group]
                            target = [(p+q)/2 for p,q in zip(x,y,strict=True)]
                            prediction = [(p+q)/2 for p,q in zip(u,v,strict=True)]
                            residual = [p-q for p,q in zip(u,x,strict=True)]
                            avg = [p-q for p,q in zip(prediction,target,strict=True)]
                            single = (125-common)*dist(u,x)**2
                            sums[0,k,c] += common*dist(target,x)**2
                            sums[1,k,c] += single+common*dist(prediction,x)**2
                            sums[2,k,c] += 125*sum(z*z for z in x)
                            sums[3,k,c] += 125*dist(u,x)**2
                            sums[4,k,c] += single+common*dist(target,prediction)**2
                            sums[5,k,c] += common*dist(residual,avg)**2
    assert n==37696
    check(sums/(250*n),score(seed))


if __name__=='__main__':
    for seed in (142,251):
        audit(seed)
