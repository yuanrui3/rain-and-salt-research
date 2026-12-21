"""Independent finite checks of the Lr/4 bound. Arithmetic in sixteenths."""
from itertools import product, combinations_with_replacement, combinations
from math import factorial
from collections import Counter


def check():
    # 16 possible states. Use exact symmetry multiplicities for ordered tuples.
    states = list(product((0,4,8,16), repeat=2))
    count = high = 0
    for four in combinations_with_replacement(states,4):
        copies = 24
        for k in Counter(four).values():
            copies //= factorial(k)
        count += copies
        def w(i,j):
            x,y = four[i]
            z,t = four[j]
            left = max(0,max(x,z)-2)
            right = min(16,min(x,z)+2)
            return max(0,abs(y-t)-max(0,left-right))
        twice = 2*max(w(0,1)+w(2,3),w(0,2)+w(1,3),w(0,3)+w(1,2))
        for i,j,k in combinations(range(4),3):
            gap = w(i,j)+w(j,k)+w(i,k)-twice
            assert gap<=4
            high = max(high,gap)
    assert count==16**4 and high==4
    print('PASS all 65,536 ordered choices by permutation symmetry and sharp coefficient')


if __name__=='__main__':
    check()
