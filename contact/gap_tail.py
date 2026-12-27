"""Finite-horizon Bayes overlap with sign-stable tails."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from gap_odds import audit,states,PRIORS,cases


@lru_cache(None)
def power(k):
    return F(3,2)**k


def label(k,pair,left,mode,prior,strict=False):
    if not mode:
        return k
    if mode==2 and left:
        k0 = k+int(pair[0]==0)-int(pair[1]==0)
        remaining = left-1
    else:
        k0,remaining = k,left
    if prior<=(1-prior)*power(k0-remaining):
        return 'p'
    boundary = (1-prior)*power(k0+remaining)
    if prior>boundary or (not strict and prior==boundary):
        return 'q'
    return k


def stream(x,y,mode,prior,strict=False):
    live = {}
    sizes = []
    for i,(a,b) in enumerate(zip(x,y,strict=True)):
        nxt = defaultdict(lambda:[0,0])
        for key in states(a,b):
            def put(k,w,n):
                if isinstance(k,int):
                    side = label(k,key,len(x)-1-i,mode,prior,strict)
                    if side=='q':
                        q = w*power(k)
                        assert q.denominator==1
                        w = q.numerator
                else:
                    side = k
                cell = nxt[key,side]
                cell[0] += w
                cell[1] += n
            if not i:
                put(0,1,1)
            for ((u,v),k),(w,n) in live.items():
                if abs(key[0]-u)>1 or abs(key[1]-v)>1:
                    continue
                step = v if k=='q' else u
                t = k+int(u==0)-int(v==0) if isinstance(k,int) else k
                put(t,w*(2 if step==0 else 3),n)
        live = nxt
        sizes.append(len(live))
    error = F(0)
    for (_,k),(w,n) in live.items():
        if k=='p':
            error += prior*w
        elif k=='q':
            error += (1-prior)*w
        else:
            error += w*min(prior,(1-prior)*power(k))
    return sum(n for w,n in live.values()),error/(3*6**(len(x)-1)),sizes


def evaluate(x,y,reference=True):
    if reference:
        _,n,risks,_ = audit(x,y)
    result = []
    for i,prior in enumerate(PRIORS):
        runs = [stream(x,y,m,prior) for m in range(3)]
        assert all(row[:2]==runs[0][:2] for row in runs)
        if reference:
            assert runs[0][:2]==(n,risks[i])
        sizes = [row[2] for row in runs]
        violations = sum(not (a>=b>=c) for a,b,c in zip(*sizes,strict=True))
        result.append([*(max(row) for row in sizes),*(sum(row) for row in sizes),violations])
    return result


def main():
    print('case prior peaks_unmerged_simple_tight sums_unmerged_simple_tight nesting_violations')
    signals = list(product(range(1,4),repeat=4))
    totals = [[0]*7 for _ in PRIORS]
    for x,y in product(signals,repeat=2):
        for t,row in zip(totals,evaluate(x,y),strict=True):
            for i,v in enumerate(row):
                t[i] = max(t[i],v) if i<3 else t[i]+v
    for p,row in zip(PRIORS,totals,strict=True):
        print('all4',p,*row)
    for mode in ('neural','reference'):
        for seed,s,t,i,j,q in cases(mode):
            rows = evaluate(q[s].tolist()+[int(q[s,i])],q[t].tolist()+[int(q[t,j])])
            for p,row in zip(PRIORS,rows,strict=True):
                print(mode+str(seed),p,*row)
    for n in (8,16,32,64,128):
        for p,row in zip(PRIORS,evaluate([1]*n,[2]*n,False),strict=True):
            print(n,p,*row)


if __name__=='__main__':
    main()
