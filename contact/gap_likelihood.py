"""Exact overlap under a step-limited uniform transition law."""
from collections import Counter
from fractions import Fraction
from itertools import product
from gap_mask import mul
from test_anchor_action import cases


def options(x,y,reset):
    if reset and x==y:
        return [x]
    return list(range(max(x,y)-1,min(x,y)+2))


def estimate(x,y,d,reset):
    first = options(x[0],y[0],reset)
    states = Counter((v-x[0],v-y[0],0,0) for v in first)
    mask = 9 if len(first)==2 else int(bool(first))
    for i in range(1,len(x)):
        current = options(x[i],y[i],reset)
        new = Counter()
        for (a,b,p,q),n in states.items():
            for z in current:
                u,v = z-x[i],z-y[i]
                if max(abs(u-a),abs(v-b))<=d:
                    new[u,v,p+(a==0 or d==2),q+(b==0 or d==2)] += n
        states = new
        if reset:
            edge = sum(1<<(2*j+k) for j,t in enumerate(first) for k,w in enumerate(current)
                       if all(abs(w-s[i]-t+s[i-1])<=d for s in (x,y)))
            mask = mul(mask,edge)
            first = current
    if reset:
        assert bool(mask)==bool(states)
    total = Fraction(0)
    for (_,_,p,q),n in states.items():
        k = max(p,q)
        total += Fraction(n,6*3**k*2**(len(x)-1-k))
    return sum(states.values()),total


def prob(x,z,d):
    errors = [p-q for p,q in zip(z,x,strict=True)]
    out = Fraction(1,3)
    for u,v in zip(errors,errors[1:]):
        valid = [a for a in (-1,0,1) if abs(a-u)<=d]
        if v not in valid:
            return Fraction(0)
        out /= len(valid)
    return out


def audit(x,y,d):
    counts = []
    for flag in (False,True):
        n = 0
        mass = Fraction(0)
        for z in product(*(options(p,q,flag) for p,q in zip(x,y,strict=True))):
            m = min(prob(x,z,d),prob(y,z,d))
            n += m>0
            mass += m/2
        assert (n,mass)==estimate(x,y,d,flag)
        counts.append((n,mass))
    assert bool(counts[0][0])==bool(counts[1][0])
    return counts


def controls(d):
    laws = {}
    for x in product(range(1,4),repeat=3):
        law = {}
        for e in product((-1,0,1),repeat=3):
            if any(abs(a-b)>d for a,b in zip(e,e[1:])):
                continue
            z = tuple(a+b for a,b in zip(x,e,strict=True))
            law[z] = Fraction(1,3*(3 if not e[0] or d==2 else 2)*(3 if not e[1] or d==2 else 2))
        assert sum(law.values())==1
        laws[x] = law
    for x,y in product(laws,repeat=2):
        shared = laws[x].keys()&laws[y].keys()
        for flag,result in zip((False,True),audit(x,y,d),strict=True):
            keep = [z for z in shared if not flag or all(a!=b or v==a for a,b,v in zip(x,y,z,strict=True))]
            assert result==(len(keep),sum(min(laws[x][z],laws[y][z]) for z in keep)/2)


def main():
    print('mode phase cap count error restricted_count restricted_contribution fraction')
    for d in (1,2):
        controls(d)
        for mode in ('neural','reference'):
            for seed,s,t,i,j,q in cases(mode):
                x = q[s].tolist()+[int(q[s,i])]
                y = q[t].tolist()+[int(q[t,j])]
                assert 0<min(x+y)<=max(x+y)<255
                (n,m),(a,b) = audit(x,y,d)
                if d==2:
                    expected = {('neural',251):Fraction(8,14348907),
                                ('reference',142):Fraction(16,43046721),
                                ('reference',251):Fraction(128,129140163)}
                    assert m==expected[mode,seed]
                print(mode,seed,d,n,m,a,b,b/m if m else 'undefined')


if __name__=='__main__':
    main()
