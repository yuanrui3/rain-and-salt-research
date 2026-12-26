"""Frost and support records for the fixed synthetic material."""
from math import isfinite


def quantize(value,width):
    if width not in (1,2) or not isfinite(value) or not 0<=value<=1:
        raise ValueError('Invalid normalized value or width')
    a,b = float(value).as_integer_ratio()
    return (2*a*(256**width-1)+b)//(2*b)


def support(j):
    if type(j) is not int or not 0<=j<=255:
        raise ValueError('Expected byte')
    x = min(1.,max(0.,(j/255-.04)/.90))
    return x*x*(3-2*x)


def pack(f,g,j,fmt):
    width = {'J8':1,'G8':1,'J16':2}[fmt]
    if not abs(support(j)-g)<=1e-12:
        raise ValueError('Mismatched support')
    return quantize(f,width).to_bytes(width,'big')+bytes([quantize(g,1) if fmt=='G8' else j])


def unpack(data,fmt):
    width = {'J8':1,'G8':1,'J16':2}[fmt]
    if type(data) is not bytes or len(data)!=width+1:
        raise ValueError('Invalid record')
    frost = int.from_bytes(data[:-1],'big')/(256**width-1)
    return frost,data[-1]/255 if fmt=='G8' else support(data[-1])
