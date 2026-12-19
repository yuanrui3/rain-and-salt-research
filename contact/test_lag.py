"""Independent check via geometric series and equivalence within each pair."""
from fractions import Fraction as Q
from itertools import product

from lag import simulate


def pulse(a, b, k):
    if k < 0:
        return 0
    if a == b:
        weight = (k+1)*a**k
    else:
        weight = (a**(k+1)-b**(k+1))/(a-b)
    return 80*(1-a)*(1-b)*weight


def check():
    groups = [set() for _ in range(3)]
    calibrated = set()
    endpoints = {}
    for i, j in product(range(4), repeat=2):
        a, b = Q(i, 4), Q(j, 4)
        x, y = simulate(a, b)
        z = simulate(a, b, erase=True)[1]
        for t in range(13):
            wanted = pulse(a, b, t-2) + pulse(a, b, t-3)
            physical = 0 if t < 2 else 80*(1-a) if t == 2 else 80*(1-a*a)*a**(t-3)
            if y[t] != wanted or x[t] != physical:
                raise ValueError('pulse')
            if t >= 6 and y[t]-z[t] != b**(t-5)*y[5]:
                raise ValueError('history')
        if 1-y[2]/(80-20*j) != a:
            raise ValueError('calibration')
        rounded = tuple(divmod(2*v.numerator+v.denominator, 2*v.denominator)[0]
                        for v in y)
        sparse = tuple(rounded[t] for t in (0, 1, 6, 9, 12))
        for keys, key in zip(groups, (y, rounded, sparse)):
            keys.add(key)
        calibrated.add((sparse, j))
        endpoints[i] = (x[6] > 10, max(t for t, v in enumerate(x) if v > 10))
    if [len(s) for s in groups] != [10]*3 or len(calibrated) != 16:
        raise ValueError('record partition')
    if endpoints != {0: (False, 3), 1: (False, 4), 2: (False, 5), 3: (True, 7)}:
        raise ValueError('physical endpoints')
    print('PASS 16 pairs, 208 visits, reset tails and record partitions')


if __name__ == '__main__':
    check()
