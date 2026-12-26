"""Signed bounded slope pairs stored as one integer."""
from fractions import Fraction
from math import hypot, sqrt


def limit(bits):
    if type(bits) is not int or bits not in (8,11,12):
        raise ValueError('Unsupported slope width')
    return (1 << (bits-1))-1


def encode_pair(v,bits):
    m = limit(bits)
    x,y,z = map(Fraction,map(float,v))
    if z<=0 or max(abs(x),abs(y))*4>z:
        raise ValueError('Outside slope domain')
    def code(t):
        k = int(4*m*abs(t)/z+Fraction(1,2))
        return m-k if t<0 else m+k
    return (code(x)<<bits)|code(y)


def decode_pair(word,bits):
    m = limit(bits)
    if type(word) is not int or word<0 or word>=1<<(2*bits):
        raise ValueError('Invalid packed word')
    a,b = divmod(word,1<<bits)
    if max(a,b)>2*m:
        raise ValueError('Reserved slope')
    x,y = (a-m)/(4*m),(b-m)/(4*m)
    length = hypot(x,y,1)
    return x/length,y/length,1/length


def bound(bits):
    return sqrt(2)/(2*limit(bits))
