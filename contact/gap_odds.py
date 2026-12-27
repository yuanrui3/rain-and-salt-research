"""Exact segment joins for two bounded Markov error paths."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from gap_likelihood import cases,options,prob,estimate

PRIORS = (F(1,2),F(1,3))


def states(x,y):
    return [(v-x,v-y) for v in options(x,y,False)]


def link(s,t):
    return {(a,b,int(a[0]==0)-int(a[1]==0)):(2 if a[0]==0 else 3,1)
            for a,b in product(s,t) if max(abs(i-j) for i,j in zip(a,b,strict=True))<=1}


def compose(left,right):
    out = {}
    for (a,b,i),(p,m) in left.items():
        for (c,d,j),(q,n) in right.items():
            if b==c:
                key = a,d,i+j
                w,k = out.get(key,(0,0))
                out[key] = w+p*q,k+m*n
    return out


def risks(table,n):
    pool = defaultdict(lambda:[0,0])
    count = 0
    risk = [0,0]
    for (a,b,k),(weight,m) in table.items():
        count += m
        p = F(weight,3*6**(n-1))
        q = p*F(3,2)**k
        pool[a,b][0] += p
        pool[a,b][1] += q
        for j,r in enumerate(PRIORS):
            risk[j] += min(p*r,q*(1-r))
    coarse = [sum(min(p*r,q*(1-r)) for p,q in pool.values()) for r in PRIORS]
    assert all(a<=b for a,b in zip(risk,coarse,strict=True))
    return count,risk,coarse


def audit(x,y):
    local = [states(a,b) for a,b in zip(x,y,strict=True)]
    edges = [link(a,b) for a,b in zip(local[:-1],local[1:],strict=True)]
    front = [{(s,s,0):(1,1) for s in local[0]}]
    for edge in edges:
        front.append(compose(front[-1],edge))
    back = {(s,s,0):(1,1) for s in local[-1]}
    for j in reversed(range(len(local))):
        assert compose(front[j],back)==front[-1]
        if j:
            back = compose(edges[j-1],back)
    n,r,c = risks(front[-1],len(x))
    literal = [0,0]
    count = 0
    for z in product(*(range(max(a,b)-1,min(a,b)+2) for a,b in zip(x,y,strict=True))):
        p,q = prob(x,z,1),prob(y,z,1)
        if p and q:
            count += 1
            for j,v in enumerate(PRIORS):
                literal[j] += min(v*p,(1-v)*q)
    assert (count,literal)==(n,r)
    assert estimate(x,y,1,False)==(count,r[0])
    return len(front[-1]),n,r,c


def main():
    signals = list(product(range(1,4),repeat=4))
    totals = [0,0]
    max_entries = nonempty = 0
    for x,y in product(signals,repeat=2):
        cells,n,r,c = audit(x,y)
        max_entries = max(max_entries,cells)
        nonempty += n>0
        for j in range(2):
            totals[j] += c[j]>r[j]
    print('pairs nonempty max_entries pooled_over_1_2 pooled_over_1_3')
    print(len(signals)**2,nonempty,max_entries,*totals)
    print('material phase entries transcripts exact_half exact_third pooled_half pooled_third')
    for mode in ('neural','reference'):
        for seed,s,t,i,j,q in cases(mode):
            cells,n,r,c = audit(q[s].tolist()+[int(q[s,i])],q[t].tolist()+[int(q[t,j])])
            print(mode,seed,cells,n,*r,*c)


if __name__=='__main__':
    main()
