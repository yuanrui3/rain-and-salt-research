"""Separate physical Markov transitions from visible readings."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from gap_odds import audit,cases,PRIORS

ERRORS = (-1,0,1)


def full(x,d):
    law = {}
    for e in product(ERRORS,repeat=len(x)):
        p = F(1,3)
        for a,b in zip(e,e[1:]):
            if abs(a-b)>d:
                p = 0
                break
            p /= sum(abs(a-k)<=d for k in ERRORS)
        if p:
            law[tuple(u+v for u,v in zip(x,e,strict=True))] = p
    assert sum(law.values())==1
    return law


def endpoints(x,d,n):
    kernel = [[F(int(abs(i-j)<=d),sum(abs(i-k)<=d for k in ERRORS))
               for j in ERRORS] for i in ERRORS]
    m = kernel
    for _ in range(n-1):
        m = [[sum(p*q for p,q in zip(row,col,strict=True)) for col in zip(*kernel,strict=True)] for row in m]
    result = {(x[0]+i,x[-1]+j):m[i+1][j+1]/3 for i,j in product(ERRORS,repeat=2) if m[i+1][j+1]}
    assert sum(result.values())==1
    return result


def overlap(x,y,r):
    return sum((min(r*x[k],(1-r)*y[k]) for k in x.keys()&y.keys()),F(0))


def integer_path(x,d,n):
    weights = {(i,i):1 for i in ERRORS}
    for _ in range(n):
        nxt = defaultdict(int)
        for (i,j),w in weights.items():
            for k in ERRORS:
                if abs(j-k)<=d:
                    nxt[i,k] += w*(2 if d==2 or j==0 else 3)
        weights = nxt
    assert sum(weights.values())==3*6**n
    return {(x[0]+i,x[-1]+j):F(w,3*6**n) for (i,j),w in weights.items()}


def protocols(x,d):
    a = endpoints(x,d,1)
    b = endpoints(x,d,len(x)-1)
    assert a==full((x[0],x[-1]),d)
    assert b==integer_path(x,d,len(x)-1)
    if d==2:
        assert a==b
    if len(x)>3:
        return a,b
    c = full(x,d)
    marginal = defaultdict(F)
    for (i,_,j),mass in c.items():
        marginal[i,j] += mass
    assert marginal==b
    return a,b,c


def score_all(d):
    bank = {x:protocols(x,d) for x in product(range(1,4),repeat=3)}
    totals = [[F(0)]*3 for _ in PRIORS]
    counts = [[[0]*3 for _ in range(3)] for _ in PRIORS]
    examples = {}
    for x,y in product(bank,repeat=2):
        if d==1:
            a = audit(x[::2],y[::2])[2]
            c = audit(x,y)[2]
        for i,p in enumerate(PRIORS):
            row = [overlap(u,v,p) for u,v in zip(bank[x],bank[y],strict=True)]
            if d==1:
                assert (a[i],c[i])==(row[0],row[2])
            assert row[2]<=row[1]
            for j,value in enumerate(row):
                totals[i][j] += value
            for j,delta in enumerate((row[1]-row[0],row[2]-row[1],row[2]-row[0])):
                sign = (delta>0)-(delta<0)
                counts[i][j][1+sign] += 1
                if j==2 and sign:
                    examples.setdefault((p,sign),(x,y,row))
    for i,p in enumerate(PRIORS):
        print('mean',d,p,*(t/len(bank)**2 for t in totals[i]))
        for name,values in zip(('B-A','C-B','C-A'),counts[i],strict=True):
            assert sum(values)==729
            print('decrease tie increase',name,*values)
        for sign in (-1,1):
            if (p,sign) in examples:
                x,y,row = examples[p,sign]
                print('example',sign,x,y,*row)


def main():
    for d in (1,2):
        score_all(d)
    print('material phase prior A B C')
    for mode in ('neural','reference'):
        for seed,s,t,i,j,q in cases(mode):
            x = q[s].tolist()+[int(q[s,i])]
            y = q[t].tolist()+[int(q[t,j])]
            xlaw,ylaw = protocols(x,1),protocols(y,1)
            for prior,c in zip(PRIORS,audit(x,y)[2],strict=True):
                a,b = [overlap(u,v,prior) for u,v in zip(xlaw,ylaw,strict=True)]
                assert c<=b
                print(mode,seed,prior,a,b,c)


if __name__=='__main__':
    main()
