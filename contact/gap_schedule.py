"""Choose one additional observation at fixed endpoints."""
from collections import defaultdict
from gap_clock import F,ERRORS,endpoints,overlap,PRIORS,audit,cases


def triple(x,k,fast):
    a,b = (1,1) if fast else (k,17-k)
    left = endpoints([0,0],1,a)
    right = endpoints([0,0],1,b)
    law = {(x[0]+i,x[k]+j,x[-1]+l):3*p*q
           for (i,j),p in left.items() for (h,l),q in right.items() if j==h}
    weights = {((e,),e):1 for e in ERRORS}
    for n in range(1,a+b+1):
        nxt = defaultdict(int)
        for (obs,prev),w in weights.items():
            for e in ERRORS:
                if abs(prev-e)<=1:
                    key = obs+(e,) if n in (a,a+b) else obs
                    nxt[key,e] += w*(2 if prev==0 else 3)
        weights = nxt
    assert law=={(x[0]+i,x[k]+j,x[-1]+l):F(w,3*6**(a+b))
                 for ((i,j,l),_),w in weights.items()}
    assert sum(law.values())==1
    marginal = defaultdict(F)
    for (i,_,l),p in law.items():
        marginal[i,l] += p
    assert marginal==endpoints(x,1,a+b)
    return law


def best(row):
    return [k+1 for k,v in enumerate(row) if v==min(row)]


def report(label,true,fast):
    k = best(fast)[0]-1
    print(label,'fixed',best(true),min(true),'short',best(fast),min(fast),
          'actual',true[k],'regret',true[k]-min(true))


def main():
    for idx,p in enumerate(PRIORS):
        rows = []
        print('prior',p)
        for mode in ('neural','reference'):
            for seed,s,t,i,j,q in cases(mode):
                x = q[s].tolist()+[int(q[s,i])]
                y = q[t].tolist()+[int(q[t,j])]
                upper = overlap(endpoints(x,1,17),endpoints(y,1,17),p)
                lower = audit(x,y)[2][idx]
                true,fast = [[overlap(triple(x,k,f),triple(y,k,f),p)
                              for k in range(1,17)] for f in (False,True)]
                assert lower<=min(true)<=max(true)<=upper
                report((mode,seed),true,fast)
                rows.append((true,fast))
        assert len(rows)==3
        a,b = [[sum(col)/3 for col in zip(*group,strict=True)]
               for group in zip(*rows,strict=True)]
        report('shared',a,b)
        oracle = sum(min(t) for t,_ in rows)/3
        print('gap fixed short',min(a)-oracle,a[best(b)[0]-1]-oracle)


if __name__=='__main__':
    main()
