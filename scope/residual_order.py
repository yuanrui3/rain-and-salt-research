"""Query-independent metadata for a pair of half-up rounded frost values."""
from fractions import Fraction as F


def encode(x,y):
    x,y = F(x),F(y)
    if not (0 <= x <= F(867,4) and 0 <= y <= F(867,4)):
        raise ValueError('Frost outside physical range')
    a,b = int(x+F(1,2)),int(y+F(1,2))
    d = (x-a)-(y-b)
    return a,b,(d>0)-(d<0)


def query(record,i,j):
    a,b,label = record
    if any(type(k) is not int or not 0 <= k <= 217 for k in (a,b,i,j)):
        raise ValueError('Invalid frost code')
    if type(label) is not int or label not in (-1,0,1):
        raise ValueError('Invalid order')
    twice = 2*((i-j)-(a-b))-label
    return (twice < 2 or i == 0 or j == 217) and (twice > -2 or j == 0 or i == 217)
