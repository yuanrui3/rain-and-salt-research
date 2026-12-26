"""Two-byte tag-free layout, only liquid codes carry restart heat."""
from fractions import Fraction
from joint_bytes import starts,pack,unpack

BASE = starts[-1]
LEVELS = 65536-BASE


def frozen(j,k):
    return pack(j,k).to_bytes(2,'big')


def liquid(h):
    h = Fraction(h)
    if not 0<=h<=1:
        raise ValueError('Heat outside supported interval')
    i = min(LEVELS-1,int(h*LEVELS))
    return (BASE+i).to_bytes(2,'big')


def read(data):
    if type(data)!=bytes or len(data)!=2:
        raise ValueError('Expected two bytes')
    value = int.from_bytes(data,'big')
    if value<BASE:
        return unpack(value),None
    return (0,0),Fraction(2*(value-BASE)+1,2*LEVELS)
