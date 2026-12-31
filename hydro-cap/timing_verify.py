"""Exact rational controls on the reduced timing bounds. No fitting."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path


C,U,R = F(10),F(4),F(9,10)


def state(start,p):
    # Formula via pre-recharge stocks with a final accounting identity.
    held = []
    x = start
    for amount in p:
        held.append(min(C, x+amount))
        x = held[-1]*R
    shed = sum(p)+start-held[-1]-(1-R)*sum(held[:-1])
    return x,shed


def ledger(start,p):
    # Independent check via accepted fluxes and recharge.
    x = start
    shed = recharge = F(0)
    for amount in p:
        assert 0 <= amount <= U
        intake = min(C-x,amount)
        shed += amount-intake
        x += intake
        drain = x/10
        recharge += drain
        x -= drain
        assert 0 <= x <= R*C
    assert start+sum(p) == x+recharge+shed
    return x,shed


def blend(lo,hi,amount):
    left,right = sum(lo),sum(hi)
    assert left <= amount <= right
    if left == right:
        return lo
    t = (amount-left)/(right-left)
    return tuple(a+t*(b-a) for a,b in zip(lo,hi))


def bounds(x,n,amount):
    assert 0 <= x <= R*C and n>=1 and 0<=amount<=n*U
    k,part = divmod(amount,U)
    first = (U,)*k + ((part,) if part else ())
    tail = (F(0),)*(n-len(first))
    first += tail
    last = first[::-1]
    candidates = [first] if not part else [
        (U,)*i+(part,)+(U,)*(k-i)+tail for i in range(k+1)]
    high = max(candidates,key=lambda p:state(x,p)[1])
    accepted = []
    before = x
    for _ in range(n):
        admitted = min(C-before,U)
        accepted.append(admitted)
        before = R*(before+admitted)
    budget = sum(accepted)
    if state(x,last)[1] == 0:
        best = last
        branch = 'latest'
    elif amount >= budget:
        best = blend(tuple(accepted),(U,)*n,amount)
        branch = 'full'
    else:
        factor = (C-R**(n-1)*x)/sum(R**i*v for i,v in enumerate(reversed(last)))
        assert 0 < factor <= 1
        threshold = tuple(factor*v for v in last)
        assert state(x,threshold)==(R*C,0)
        best = blend(threshold,tuple(accepted),amount)
        branch = 'scaled'
    for p in (first,last,high,best):
        assert len(p)==n and sum(p)==amount
        assert state(x,p)==ledger(x,p)
    low_x = state(x,first)[0]
    high_x = state(x,last)[0]
    low_r = max(F(0),amount-budget)
    high_r = state(x,high)[1]
    assert ledger(x,best)==(high_x,low_r)
    return low_x,high_x,low_r,high_r,branch,best


def check():
    if not __debug__:
        raise SystemExit('Enable assertions')
    branches = set()
    cases = 0
    for n in range(1,5):
        for x in map(F,(0,3,8,9)):
            groups = {}
            for seq in product(range(5),repeat=n):
                groups.setdefault(sum(seq),[]).append(ledger(x,tuple(map(F,seq))))
            assert set(groups)==set(range(4*n+1))
            for a,rows in groups.items():
                lo,hi,min_r,max_r,branch,best = bounds(x,n,F(a))
                branches.add(branch)
                xs,rs = zip(*rows)
                assert (min(xs),max(xs),max(rs))==(lo,hi,max_r)
                assert min(rs)>=min_r
                if all(v.denominator==1 for v in best):
                    assert (hi,min_r) in rows
                cases += 1
    assert branches=={'latest','full','scaled'}
    assert cases==176
    out = [ledger(F(8),p)[1] for p in ((4,1,0),(0,1,4),(1,4,0))]
    assert out==[F(2),F('1.38'),F('2.1')]
    assert max(out[:2])<out[2]==bounds(F(8),3,F(5))[3]
    try:
        bounds(F('9.1'),2,F(4))
    except AssertionError:
        pass
    else:
        raise AssertionError('uncommitted state admitted')
    assert '2.1' in Path(__file__).with_name('Timing.md').read_text()
    print('PASS rational envelopes, common witness, counterexample and scope',cases)


if __name__ == '__main__':
    check()
