"""Exact four-bit experiment. No logs, training or driving interface."""
from fractions import Fraction as F
from itertools import product, permutations
from math import prod

WORDS = tuple(product((0,1),repeat=4))
RATES = tuple(map(F,('0','1/16','1/8','1/4','1/2','3/4')))
HALF = F(1,2)


def sensor(truth,bits):
    return F(3**sum(x==y for x,y in zip(truth,bits)),256)


def model(q):
    # Joint distribution of the final state and the observed word.
    law = {x:HALF*prod(q if a!=b else 1-q for a,b in zip(x,x[1:])) for x in WORDS}
    assert sum(law.values())==1
    mass = {w:tuple(sum(law[x]*sensor(x,w) for x in WORDS if x[-1]==y)
                    for y in (0,1)) for w in WORDS}
    assert all(sum(v[y] for v in mass.values())==HALF for y in (0,1))
    return mass


def pool(mass,key):
    groups = {}
    for w,(neg,pos) in mass.items():
        group = groups.setdefault(key(w),[F(),F()])
        group[0] += pos
        group[1] += neg+pos
    return {w:F(*groups[key(w)]) for w in WORDS}


def predict(q,w):
    # Independent recursive update from a stationary prior.
    p = HALF
    for bit in w:
        prior = (1-p)*q+p*(1-q)
        odds = 3 if bit else F(1,3)
        p = odds*prior/(odds*prior+1-prior)
    return p


def predictors(mass,q):
    now = pool(mass,lambda w:w[-1])
    count = pool(mass,lambda w:(w[-1],sum(w[:-1])))
    full = pool(mass,lambda w:w)
    reverse = {w:full[w[2::-1]+w[-1:]] for w in WORDS}
    for w in WORDS:
        assert now[w]==F(1+2*w[-1],4)
        assert all(count[v+w[-1:]]==count[w] for v in permutations(w[:-1]))
        assert full[w]==predict(q,w)
        assert all(a[w]+a[tuple(1-x for x in w)]==1 for a in (now,count,full))
    if q==0:
        assert full==count==reverse
    if q==HALF:
        assert full==count==now==reverse
    if q==F(1,4):
        words = ((0,0,1,1),(0,1,0,1),(1,0,0,1))
        assert tuple(full[w] for w in words)==(F(11,14),F(63,94),F(21,34))
        assert all(count[w]==F(225,322) for w in words)
    return dict(current=now,count=count,ordered=full,reversed=reverse)


def risk(a,mass):
    return sum(neg*a[w]**2+pos*(1-a[w])**2 for w,(neg,pos) in mass.items())


def distance(a,b,mass):
    return sum(sum(mass[w])*(a[w]-b[w])**2 for w in WORDS)


def conditional(a,patterns):
    return sum((sensor(x,w) for x in patterns for w in WORDS if a[w]>=HALF),F())/len(patterns)


def evaluate(q):
    mass = model(q)
    forecasts = predictors(mass,q)
    rows = {}
    for rule,a in forecasts.items():
        misses = 2*sum((mass[w][1] for w in WORDS if a[w]<HALF),F())
        ties = sum((sum(mass[w]) for w in WORDS if a[w]==HALF),F())
        clean = conditional(a,[(0,0,0,0)])
        artifact = conditional(a,[(0,0,0,1)])
        early = conditional(a,[(1,1,0,0),(0,0,0,0)]) if q else None
        late = conditional(a,[(1,1,1,0),(1,0,0,0)]) if q else None
        rows[rule] = risk(a,mass),misses,early,late,clean,artifact,ties
    assert rows['current'][:2]==(F(3,16),F(1,4))
    for coarse,fine in [('current','count'),('count','ordered'),('reversed','ordered')]:
        assert rows[coarse][0]-rows[fine][0]==distance(forecasts[fine],forecasts[coarse],mass)
    changed = [w for w in WORDS if
               (forecasts['ordered'][w]>=HALF)!=(forecasts['count'][w]>=HALF)]
    diff = F(len(changed),16)
    probability = sum((sum(mass[w]) for w in changed),F())
    a,b = rows['ordered'],rows['count']
    joint = None if not q else a[0]<b[0] and all(x<=y for x,y in zip(a[1:4],b[1:4]))
    return rows,diff,probability,joint


def table():
    print('| Switch | Information | Brier | Miss | Early | Late | Clear | Artifact | Tie mass |')
    print('|---:|---|---:|---:|---:|---:|---:|---:|---:|')
    results = {q:evaluate(q) for q in RATES}
    for q,(rows,_,_,_) in results.items():
        for rule,row in rows.items():
            print('|',q,'|',rule,'|',' | '.join(str(x) if x is not None else '—' for x in row),'|')
    print()
    print('| Switch | Count loss minus ordered | Different votes by word | Different votes by mass | Joint win |')
    print('|---:|---:|---:|---:|---|')
    for q,(rows,freq,prob,joint) in results.items():
        gain = rows['count'][0]-rows['ordered'][0]
        print('|',q,'|',gain,'|',freq,'|',prob,'|',{True:'yes',False:'no',None:'—'}[joint],'|')


if __name__=='__main__':
    assert __debug__
    table()
