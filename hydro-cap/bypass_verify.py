"""Rational extremal schedules and separate admission accounting."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path

C, R = F(10), F(9,10)


def ledger(x, p, limit):
    # Allocate bypass, fill and drainage explicitly.
    initial = x
    shed = transfer = F(0)
    for amount in p:
        bypass = max(F(0),amount-limit)
        spill = max(F(0),amount-bypass-(C-x))
        x += amount-bypass-spill
        shed += bypass+spill
        loss = x/10
        x -= loss
        transfer += loss
    assert initial+sum(p)==x+transfer+shed
    return x,shed


def admitted(x, p, limit):
    # Evaluate each prefix by its affine upper bounds, without simulating
    # the transfer sequence or dividing by a rate.
    v = [min(amount,limit) for amount in p]
    pre = []
    for i in range(len(v)):
        ceiling = C
        total = F(0)
        for j in range(i,-1,-1):
            ceiling = min(ceiling,C*R**(i-j)+total)
            total += v[j]*R**(i-j)
        pre.append(min(x*R**i+total,ceiling))
    a = tuple(y-z for y,z in zip(pre,[x]+[R*y for y in pre[:-1]]))
    return R*pre[-1],a


def mix(a,b,amount):
    assert sum(a)<=amount<=sum(b)
    if sum(a)==sum(b):
        return a
    t = (amount-sum(a))/(sum(b)-sum(a))
    return tuple(v+t*(w-v) for v,w in zip(a,b))


def extremes(x,n,u,limit,amount):
    assert 0<=x<=C and n>=1 and u>=0 and limit>0 and 0<=amount<=n*u
    full = (u,)*n
    dry = (F(0),)*n
    k,b = divmod(amount,u) if u else (0,F(0))
    v = min(u,limit)
    first = tuple(min(u,max(F(0),amount-i*u)) for i in range(n))
    high = min(amount,n*v)
    late = tuple(min(v,max(F(0),high-i*v)) for i in reversed(range(n)))
    if amount>high:
        late = mix(late,full,amount)
    assert sum(min(limit,t) for t in first)==k*v+min(b,limit)
    assert sum(min(limit,t) for t in late)==high
    _,a = admitted(x,full,limit)
    _,z = admitted(x,late,limit)
    if amount>=sum(a):
        good = mix(a,full,amount)
        branch = 'restore'
    elif sum(z)==amount:
        good = late
        branch = 'dry'
    else:
        good = mix(z,a,amount)
        branch = 'bridge'
    candidates = [first] if not b else [
        (u,)*j+(b,)+(u,)*(k-j)+dry[:n-k-1] for j in range(k+1)]
    worst = min(candidates,key=lambda p:sum(admitted(x,p,limit)[1]))
    for p in (first,late,good,worst):
        assert len(p)==n and sum(p)==amount and all(0<=t<=u for t in p)
        y,d = admitted(x,p,limit)
        assert all(0<=w<=min(t,limit) for t,w in zip(p,d))
        assert ledger(x,p,limit)==(y,amount-sum(d))
        assert ledger(x,d,limit)==(y,0)
    assert ledger(x,good,limit)==(ledger(x,late,limit)[0],max(0,amount-sum(a)))
    return (first,late,good,worst),branch


def check():
    assert __debug__
    branches = set()
    count = 0
    for cap,rate in ((0,4),(4,4),(6,4),(2,F(1,2)),(1,4)):
        for units in ((1,2) if rate==F(1,2) else (1,)):
            choices = [F(i,units) for i in range(cap*units+1)]
            for n in range(1,5):
                for x in map(F,(0,8,9,F(19,2),10)):
                    groups = {i:[] for i in range(n*cap+1)}
                    for raw in product(choices,repeat=n):
                        total = sum(raw)
                        if total.denominator==1:
                            groups[int(total)].append(ledger(x,raw,F(rate)))
                    for total,pop in groups.items():
                        assert pop
                        seqs,branch = extremes(x,n,F(cap),F(rate),F(total))
                        branches.add(branch)
                        count += 1
                        for p,index,sign in zip(seqs,(0,0,1,1),(1,-1,1,-1)):
                            exact = sign*ledger(x,p,F(rate))[index]
                            observed = min(sign*row[index] for row in pop)
                            assert observed>=exact
                            if all((z*units).denominator==1 for z in p):
                                assert observed==exact
    assert branches=={'restore','dry','bridge'}
    assert ledger(F(0),(0,6),F(4))==(F('3.6'),2)
    assert ledger(F(0),(2,4),F(4))==(F('5.22'),0)
    assert ledger(F(0),(6,0),F(4))==(F('3.24'),2)
    assert ledger(F(10),(F(1),),F(4))==(9,1)
    assert ledger(F(9),(F(1),),F(4))==(9,0)
    assert '5.22 mm' in Path(__file__).with_name('Bypass.md').read_text()
    print('PASS exact bypass witnesses, bounds and independent fluxes',count)


if __name__=='__main__':
    check()
