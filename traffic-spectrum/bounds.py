"""Bounds on changes between UAT surveys using the reported paired SD alone.

Visit identities and moments adapted from Ferenčík et al., Forests 13, 976 (2022).
https://doi.org/10.3390/f13070976, CC BY 4.0. Units converted to litres.
"""
from fractions import Fraction as F
from math import pi, sin, cos, sqrt
from pathlib import Path
import csv

HERE = Path(__file__).resolve().parent
N = 12
SD = F('44.903')
ROUND = F('0.0005')
VISITS = (1,2,3,4,5,10,15,20,25,30,35,40)


def check_moments():
    # Use t at its printed centre and s at its printed centre.
    se2 = SD**2 / N
    mu2 = F('5.033778')**2 * se2
    assert N-1 == 11
    assert F('12.9615')**2 < se2 < F('12.9625')**2
    assert F('65.245')**2 < mu2 < F('65.255')**2
    return sqrt(mu2), sqrt(se2)


def schedules():
    with (HERE.parent/'traffic/volumes.csv').open(encoding='utf8',newline='') as stream:
        rows = list(csv.DictReader(stream))
    uat, = [row for row in rows if row['plot'] == 'UAT']
    assert uat['0'] != '-'
    short = tuple(int(key) for key,val in uat.items() if key not in ('plot','0') and val != '-')
    assert short == (1,5,10,15,20,25,30,35,40)
    assert sorted(short+(2,3,4)) == list(VISITS) and len(VISITS) == N
    yield 'all', VISITS
    yield 'next', VISITS
    yield 'table9', short
    yield 'tens', tuple(p for p in short if p%10 == 0)


def spectrum(name, visits):
    m = len(visits)
    if name == 'all':
        assert m == N
        return N*(N-1)//2, N, N
    assert 2 <= m <= N
    return m-1, 4*sin(pi/(2*m))**2 if m == N else 0, 4*cos(pi/(2*m))**2


def interval(name, visits):
    k, small, large = spectrum(name, visits)
    lo = sqrt((N-1)*small/k)
    hi = sqrt((N-1)*large/k)
    return k, float(SD)*lo, float(SD)*hi, float(SD-ROUND)*lo, float(SD+ROUND)*hi


def run():
    mu, se = check_moments()
    print('compatible mean_L %.9f se_L %.9f' % (mu, se))
    print('graph visits edges minimum_L maximum_L outer_low_L outer_high_L')
    for name, visits in schedules():
        edges, *values = interval(name, visits)
        print(name, len(visits), edges, *(f'{v:.9f}' for v in values))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
