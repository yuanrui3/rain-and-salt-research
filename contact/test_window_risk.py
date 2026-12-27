"""Adversarial reload errors conditional only on the reported event counts."""
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from pathlib import Path
from window_summary import Window
from window_rank import size,rank,load_patterns


def cycle(n,k):
    assert 0<2*k<=n
    for offset in range(n):
        yield frozenset((offset+2*j)%n for j in range(k))


def valid(g):
    return all(i+1 not in g for i in g)


def family_check(n,k):
    freq = [0]*n
    for gaps in cycle(n,k):
        assert len(gaps)==k and valid(gaps)
        for i in gaps:
            freq[i]+=1
    assert freq==[k]*n
    return 2*k*(1-Q(k,n))


def small():
    for n in range(2,11):
        for k in range(1,n//2+1):
            choices = [frozenset(g) for g in combinations(range(n),k) if valid(g)]
            assert len(choices)==comb(n-k+1,k)
            allowed = set(choices)
            lottery = list(cycle(n,k))
            assert set(lottery)<=allowed
            risk = family_check(n,k)
            # Holding either side fixed against the lottery gives the same mean.
            assert all(Q(sum(len(a^b) for a in lottery),n)==risk for b in choices)
            worst = min(max(len(a^b) for a in choices) for b in choices)
            if n>=3*k-1:
                assert worst==2*k
            if (n,k)==(4,2):
                assert worst==2
                assert max(len(a^{0,3}) for a in choices)==2
            if n<=8:
                all_sets = [frozenset(g) for m in range(n+1) for g in combinations(range(n),m)]
                assert min(max(len(a^b) for a in choices) for b in all_sets)==k


def text_check():
    note = Path(__file__).with_name('WindowRank.md').read_text()
    for n in (1,9,16,33,50,1000,4000):
        count = size(n)
        assert f"| {n:,} | {count:,} | {(count-1).bit_length()} |" in note
    w = Window(0,4000,554,1499,843,104,1507)
    assert f'{rank(w):,}' in note
    n = w.last-w.first-1
    k = w.runs-1
    assert n==944 and k==103
    assert load_patterns(w)==comb(n-k+1,k)
    assert n>=3*k-1
    risk = family_check(n,k)
    assert f'{float(risk):.3f}' in note
    assert f'{2*k} errors' in note and f'{k} errors' in note


if __name__=='__main__':
    small()
    text_check()
    print('PASS small minimax games, all 944 rotations, summary sizes and replay bounds')
