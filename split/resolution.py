"""Illustrative two-sided paired sign test. No observed scores or assignments."""
from fractions import Fraction as F
from math import comb
from itertools import product
from collections import Counter

ALPHA = F(1,20)


def tail(n, k):
    if n < 1 or not 0 <= k <= n:
        raise ValueError('expected at least one resolved group')
    count = sum(comb(n,i) for i in range(min(k,n-k)+1))
    return min(F(1),F(2*count,2**n))


def power(n, p):
    return sum((comb(n,k)*p**k*(1-p)**(n-k) for k in range(n+1)
                if tail(n,k) <= ALPHA), F(0))


def enumerate_check(n):
    # Every sign string. Count equally or more imbalanced outcomes directly.
    totals = Counter(sum(pattern) for pattern in product((0,1), repeat=n))
    probability = F(0)
    for k,num in totals.items():
        extreme = sum(m for i,m in totals.items() if abs(2*i-n) >= abs(2*k-n))
        assert F(extreme, 2**n) == tail(n,k)
        if F(extreme,2**n) <= ALPHA:
            probability += F(num*4**k,5**n)
    assert probability == power(n,F(4,5))
    assert power(n,F(1,2)) <= ALPHA


def main():
    for n in range(1,17):
        enumerate_check(n)
    for n,k in ((0,0),(1,2),(1,-1)):
        try:
            tail(n,k)
        except ValueError:
            continue
        raise AssertionError('accepted invalid count')
    for n in range(1,17):
        accepted = [k for k in range((n+1)//2,n+1) if tail(n,k) <= ALPHA]
        print(n, tail(n,n), tail(n,n-1), min(accepted,default='none'),
              f'{float(power(n,F(4,5))):.6f}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print('groups all_agree one_exception minimum_wins_for_favourable_tail power_if_p_0.8')
    main()
