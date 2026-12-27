"""Equal, simultaneous lamps and the variance over individual lamp choices."""
import csv
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
from decimal import Decimal

HERE = Path(__file__).resolve().parent


def multiplier():
    scale = 10**24
    a = scale+sum(isqrt(i*scale**2) for i in (2,6))
    return (F(a,9*scale)**2,F(a+2,9*scale)**2)


def interval(s):
    value = Decimal(s)
    if not value.is_finite() or value<0:
        raise ValueError('invalid loss')
    half = F(10)**value.as_tuple().exponent/2
    return max(F(0),F(value)-half),F(value)+half


def subtract(a,b):
    return a[0]-b[1],a[1]-b[0]


def category(bounds):
    a,b = bounds
    t = F(1,10**12)
    if b < -t:
        return 'lower'
    if a > t:
        return 'higher'
    if -t<=a<=b<=t:
        return 'tie'
    return 'uncertain'


def compare(text):
    grid = {}
    for row in csv.DictReader(text.splitlines(),delimiter=' '):
        if any(int(row[k])!=0 for k in ('neg_full','neg_compact','neg_ref',
                                       'near_full','near_compact','near_ref')):
            raise ValueError('clipped or grazing')
        key = (int(row['x']),int(row['y']))
        data = grid.setdefault(key,{})
        lamp = row['lamp']
        if lamp in data:
            raise ValueError('duplicate')
        for name in ('full','compact'):
            if row[name]!=row['signed_'+name]:
                raise ValueError('signed loss mismatch')
        data[lamp] = row
    if set(grid)!={(x,y) for x in range(4) for y in range(4)}:
        raise ValueError('positions')
    scale = multiplier()
    result = {}
    for key,data in grid.items():
        if set(data)!={'Z','45+X','45-X','45+Y','45-Y','75+X','75-X','75+Y','75-Y'}:
            raise ValueError('directions')
        def losses(name):
            fields = [interval(row[name]) for row in data.values()]
            random = tuple(sum(v)/9 for v in zip(*fields))
            overhead = interval(data['Z'][name])
            together = tuple(a*b for a,b in zip(scale,overhead))
            variance = subtract(random,together)
            if variance[0]<0:
                raise ValueError('nonnegative variance not certified')
            return random,together,variance
        result[key] = tuple(subtract(c,f) for c,f in zip(losses('compact'),losses('full')))
    return result
