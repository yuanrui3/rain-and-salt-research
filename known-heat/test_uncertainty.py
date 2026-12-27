"""Exact counterexamples for bounded uncertainty of the colder branch."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
from cold import identify
from witnesses import certificate


def possible(n,eps,keep):
    # Propagate the interval of attainable gaps independently of the
    # deletion construction. The last colder thickness is exactly one.
    lo = hi = F(1)
    for observed in keep[:-1]:
        lo /= 2
        hi = hi/2 if observed else (hi+min(eps,hi))/2
    return not keep[-1] or lo<=(1+eps)/2**n<=hi


def witness(n,eps,deleted):
    assert 0<eps<=F(1,2**n)
    target = (1+eps)/2**n
    cold,warm = F(0),F(1)
    trace = []
    for j in range(1,n+2):
        q = F(1) if j==n+1 else eps/2**(j-1) if j==deleted else F(0)
        pulse = -q-cold
        cold,warm = [min(x+pulse,(x+pulse)/2) for x in (cold,warm)]
        ice = max(F(0),-cold)
        assert cold<=warm and (ice==1 if j==n+1 else 0<=ice<=eps)
        observed = ice-max(F(0),-warm)
        required = target if j==n+1 else 0
        assert (observed!=required)==(j==deleted)
        trace.append((ice,warm-cold,observed))
    return trace


def run():
    tested = subsets = 0
    for n in [1,2,3,4,5,6,7,8,16,32,64]:
        for eps in [F(1,2**n),F(1,2**(n+10)),F(1,3**(n+1))]:
            target = (1+eps)/2**n
            # Even the most permissive case with every contrast measured
            # forces the final gap before the last step to be 2**(-n).
            assert not possible(n,eps,[True]*(n+1))
            if n<=8:
                for keep in product((False,True),repeat=n+1):
                    assert possible(n,eps,keep)==(not all(keep))
                    subsets += 1
            for j in range(1,n+2):
                witness(n,eps,j)
                tested += 1
            # Same final target and no uncertainty in early cold values.
            record = [(1,0,(0,0))]*n+[(1,1,(target,target))]
            assert identify((1,1),record) is None
            assert certificate((1,1),record)==[n]
            # At eps exactly zero the target itself becomes attainable.
            assert possible(n,0,[True]*(n+1))
    assert tested==477 and subsets==3060
    article = Path(__file__).with_name('Uncertainty.md').read_text()
    assert f'{tested} single-deletion' in article and f'{subsets:,} subsets' in article
    for j,label in enumerate(['First','Second','Last'],1):
        a,b,last = witness(2,F(1,4),j)
        assert f'| {label} | {a[0]} | {b[0]} | {b[1]} | {last[2]} |' in article
    print('PASS',tested,'exact deletion witnesses and',subsets,'subsets')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
