"""Matched timing and persistent bit errors. Invented inputs only, no vehicle interface."""
from fractions import Fraction as F
from itertools import product
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from memory_control import RULES, assess

S = 10**9
P = F(1,4)
ONE = F(1)
MASKS = tuple(product((0,1),repeat=4))
RATES = (F(0),F(1,2),F(9,10),ONE)
BREAK = 5*S+S//2
CASES = ('early','late','clear','artifact')
ALL = (*RULES,'calibrated')


def chain(r):
    base = (1-P,P)
    weights = {mask:base[mask[0]]*prod(
        r*int(a==b)+(1-r)*base[b] for a,b in zip(mask,mask[1:])) for mask in MASKS}
    # Independent mixture. Allocate one random bit at each new block and copy within it.
    reconstructed = dict.fromkeys(MASKS,F())
    for cuts in product((0,1),repeat=3):
        schedule = prod(1-r if cut else r for cut in cuts)
        for values in product((0,1),repeat=1+sum(cuts)):
            weight = schedule*prod(P if bit else 1-P for bit in values)
            path = tuple(values[sum(cuts[:i])] for i in range(4))
            reconstructed[path] += weight
    assert weights==reconstructed and sum(weights.values())==1
    for j in range(4):
        assert sum(v for k,v in weights.items() if k[j])==P
    if r==1:
        assert {k:v for k,v in weights.items() if v}=={(0,)*4:1-P,(1,)*4:P}
    return weights


def anchors(case,c=None):
    if case not in CASES:
        raise ValueError('unknown case')
    if c is None:
        c = BREAK if case=='early' else 6*S
    if not 5*S<c<=6*S:
        raise ValueError('out of range')
    rows = []
    for t in range(3*S,9*S,S):
        event = case in ('early','late')
        clock = range(t-3*S//2,t+1,S//2)
        nominal = tuple(int((event and u<c) or (case=='artifact' and u==6*S)) for u in clock)
        rows.append((nominal,int(event and t<c),not event or c<=t<c+2*S))
    return tuple(rows)


def variance_check(rule,truth,label,r):
    if rule=='calibrated':
        offset,coef = P,(0,0,0,1-2*P)
    else:
        offset = 0
        coef = tuple(F(w,sum(RULES[rule])) for w in RULES[rule])
    bias = offset+sum(w*(P+(1-2*P)*x) for w,x in zip(coef,truth))-label
    slopes = [w*(1-2*x) for w,x in zip(coef,truth)]
    variance = P*(1-P)*sum(v*w*r**abs(i-j) for i,v in enumerate(slopes)
                             for j,w in enumerate(slopes))
    return bias*bias+variance


def response(rule,bits):
    if rule=='calibrated':
        return 1-P if bits[-1] else P
    weights = RULES[rule]
    return F(sum(x*w for x,w in zip(bits,weights)),sum(weights))


def score(case,rule,r,dist):
    losses,miss,false = [],[],[]
    for truth,label,target in anchors(case):
        loss = positive = F()
        for mask,prob in dist.items():
            value = response(rule,tuple(x^e for x,e in zip(truth,mask)))
            loss += prob*(value-label)**2
            positive += prob*int(2*value>=1)
        assert loss==variance_check(rule,truth,label,r)
        losses.append(loss)
        if label:
            miss.append(1-positive)
        if target:
            false.append(positive)
    event = case in ('early','late')
    assert (len(losses),len(miss),len(false))==((6,3,2) if event else (6,0,6))
    result = (sum(losses)/6,sum(miss)/3 if event else None,sum(false)/len(false))
    if r==0 and rule in RULES and case!='early':
        assert result==assess('event' if case=='late' else case,rule,P)
    if event and rule=='calibrated':
        assert result==(F(3,16),P,P)
    return result


def table():
    for t in (5*S+1,BREAK-1,BREAK,BREAK+1,6*S-1,6*S):
        case = 'early' if t<=BREAK else 'late'
        assert anchors(case,t)==anchors(case)
    assert [row[0] for row in anchors('early')][3:5]==[(1,1,0,0),(0,0,0,0)]
    assert [row[0] for row in anchors('late')][3:5]==[(1,1,1,0),(1,0,0,0)]
    assert [row[1:] for row in anchors('early')]==[row[1:] for row in anchors('late')]
    print('| Case | Copy probability | Rule | Brier | Miss | False positive | Joint win |')
    print('|---|---:|---|---:|---:|---:|---|')
    for r in RATES:
        dist = chain(r)
        for case in CASES:
            for name in ALL:
                b,m,f = score(case,name,r,dist)
                win = '—' if m is None or name=='calibrated' else (
                    'yes' if b<F(3,16) and m<=P and f<=P else 'no')
                print(f'| {case} | {r} | {name} | {b} | {m if m is not None else "—"} | {f} | {win} |')


if __name__=='__main__':
    assert __debug__
    table()
