"""Interval probabilities and a fixed-width stream for the ordered changes."""
from fractions import Fraction as Q


def weight(left,right,lo,hi,bits):
    if not 0<=left<lo<=hi<right<=1:
        raise ValueError('Cut must be strictly inside the saved interval')
    if bits not in (1,4,8):
        raise ValueError('Unexpected width')
    if not all(isinstance(x,Q) for x in (left,right,lo,hi)):
        raise TypeError('Require exact rational brackets')
    scale = (1<<bits)-1
    a,b = ((x-left)/(right-left) for x in (lo,hi))
    code = int(a*scale+Q(1,2))
    if int(b*scale+Q(1,2))!=code:
        raise ArithmeticError('Probability quantization is undecidable')
    return (a+b)/2,code


def pack(codes,bits):
    if bits not in (1,4,8):
        raise ValueError('Unexpected width')
    buf = bytearray((len(codes)*bits+7)//8)
    for i,c in enumerate(codes):
        if type(c)!=int or not 0<=c<1<<bits:
            raise ValueError('Invalid code')
        buf[i*bits//8] |= c<<((i*bits)%8)
    return bytes(buf)


def read(data,n,bits):
    if bits not in (1,4,8) or n<0 or (n*bits+7)//8!=len(data):
        raise ValueError('Incorrect width or length')
    slots = 8//bits
    out = []
    for byte in data:
        for _ in range(slots):
            byte,c = divmod(byte,1<<bits)
            if len(out)<n:
                out.append(c)
            elif c:
                raise ValueError('Nonzero padding')
    return out
