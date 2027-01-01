"""Necessary finite-time feasibility checks and an independent probability grid."""
from fractions import Fraction as F
from pathlib import Path


def rain(t):
    return (F(128,5)*t-F(56,5)*t*t)


def interval_test(capacity,error,exact):
    # Any admissible water history must survive these restrictions.
    # This checks a relaxation, never sufficiency for arbitrary physical records.
    if error<0:
        return False
    lower=0
    for t in (0,F(39,56),1):
        p=rain(t)
        target=max(0,p-10*t)
        lower=max(lower,target-error,p-10*t-capacity)
        upper=min(p,target+error)
        if exact and t==1:
            lower=max(lower,target)
            upper=min(upper,target)
        if lower>upper:
            return False
    return True


def check():
    t=F(39,56)
    peak=rain(t)-10*t
    final=rain(1)-10
    decline=peak-final
    for b in (0,decline/4,decline/2,decline,2*decline):
        for exact in (False,True):
            if exact and b<decline:
                assert not interval_test(b,peak+1,True)
                continue
            c=decline if exact else min(b,decline/2)
            claim=max(c,decline-c)
            assert interval_test(b,claim,exact)
            assert not interval_test(b,claim-F(1,10**9),exact)
    table=Path(__file__).with_name('Irreversible.md').read_text().splitlines()
    rows=[s for s in table if s.startswith('| ') and s[2].isdigit()]
    assert len(rows)==3
    for c,line in zip((0,decline/2,decline),rows):
        y=peak-c
        expected=(c,y,rain(1)-y,max(peak-y,y-final))
        assert tuple(F(x.strip()) for x in line.strip('|').split('|'))==expected
    # Enumerate all mixtures of the four ordered pairs of binary pass labels.
    n=16
    least={}
    for both in range(n+1):
        for early_only in range(n-both+1):
            for late_only in range(n-both-early_only+1):
                early=both+early_only
                late=both+late_only
                key=(early,late)
                least[key]=min(least.get(key,n),late_only)
                if late_only==0:
                    assert not (late>n//2 and late>early)
    assert len(least)==(n+1)**2
    assert all(mass==max(0,b-a) for (a,b),mass in least.items())
    print('PASS constrained peak and endpoint, three rows and',len(least),'marginal pairs')


if __name__=='__main__':
    assert __debug__
    check()
