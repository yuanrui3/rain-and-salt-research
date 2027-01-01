"""Exact marginal expectations under an invented independent flip channel."""
from fractions import Fraction as F
from itertools import product

RULES = {
    'current': (0,0,0,1),
    'previous': (0,0,1,0),
    'mean': (1,1,1,1),
    'recent': (8,12,18,27),
    'reverse past': (18,12,8,27),
}
NOISE = (F(0),F(1,8),F(1,4),F(1,2))


def point(bits,label,weights,p):
    mass = loss = positive = F()
    for errors in product((0,1),repeat=4):
        noisy = tuple(b^x for b,x in zip(bits,errors))
        prob = p**sum(errors)*(1-p)**(4-sum(errors))
        score = F(sum(w*x for w,x in zip(weights,noisy)),sum(weights))
        mass += prob
        loss += prob*(score-label)**2
        positive += prob*int(score>=F(1,2))
    assert mass==1
    return loss,positive


def oracle(case,rule,p):
    # Counts of clean-signal disagreement with each current label, in weighted units.
    # In the clearance case the 6s anchor has three stale observations and 7s has one.
    w,x,y,z = RULES[rule]
    total = w+x+y+z
    disagreement = {'event': (0,0,0,w+x+y,w,0),
                    'clear': (0,0,0,0,0,0),
                    'artifact': (0,0,0,z,x,0)}[case]
    bias2 = sum((p+(1-2*p)*F(d,total))**2 for d in disagreement)/6
    return p*(1-p)*F(w*w+x*x+y*y+z*z,total**2)+bias2


def assess(case,rule,p):
    loss,miss,false = [],[],[]
    for t in range(3,9):
        times = tuple(4*t-k for k in (6,4,2,0))  # quarter seconds
        bits = tuple(int((case=='event' and u<23) or
                         (case=='artifact' and u==24)) for u in times)
        label = int(case=='event' and 4*t<23)
        err,high = point(bits,label,RULES[rule],p)
        loss.append(err)
        if label:
            miss.append(1-high)
        if case!='event' or 23<=4*t<31:
            false.append(high)
    assert len(miss)==(3 if case=='event' else 0)
    assert len(false)==(2 if case=='event' else 6)
    brier = sum(loss)/6
    assert brier==oracle(case,rule,p)
    return brier, sum(miss)/3 if miss else None, sum(false)/len(false)


def check():
    print('| Case | Flip probability | Rule | Brier | Miss | False positive |')
    print('|---|---:|---|---:|---:|---:|')
    for case in ('event','clear','artifact'):
        for p in NOISE:
            for name in RULES:
                b,m,f = assess(case,name,p)
                if p==F(1,2):
                    assert f==(F(11,16) if name=='mean' else F(1,2))
                    assert m is None or m==1-f
                if case=='event' and name=='current':
                    assert b==m==f==p
                if case=='clear' and p==0:
                    assert b==f==0
                print(f'| {case} | {p} | {name} | {b} | {m if m is not None else "—"} | {f} |')


if __name__=='__main__':
    assert __debug__
    check()
