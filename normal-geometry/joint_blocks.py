"""Byte-aligned blocks with known pair count and known frost precision."""
from fractions import Fraction as F
from bisect import bisect_right
from joint_bytes import edges,smooth


def maximum(x,bits):
    return int((2**bits-1)*F(17,20)*smooth(x*F(5,8))+F(1,2))


def offsets(bits):
    if type(bits)!=int or bits not in (8,16):
        raise ValueError('Unsupported precision')
    result = [0]
    for left,right in edges:
        a,b = maximum(left,bits),maximum(right,bits)
        if a!=b:
            raise ArithmeticError('Unresolved coverage endpoint')
        result.append(result[-1]+a+1)
    return tuple(result)


class Block:
    def __init__(self,bits):
        self.starts = offsets(bits)
        self.radix = self.starts[-1]

    def size(self,count):
        if type(count)!=int or count not in range(1,6):
            raise ValueError('Expected one to five pairs')
        return ((self.radix**count-1).bit_length()+7)//8

    def encode(self,items):
        size = self.size(len(items))
        value = 0
        for j,k in items:
            if (type(j)!=int or type(k)!=int or not 0<=j<=255
                    or not 0<=k<self.starts[j+1]-self.starts[j]):
                raise ValueError('Outside the shared thickness domain')
            value = value*self.radix+self.starts[j]+k
        return value.to_bytes(size,'big')

    def decode(self,data,count):
        if type(data)!=bytes or len(data)!=self.size(count):
            raise ValueError('Wrong block length')
        value = int.from_bytes(data,'big')
        if value>=self.radix**count:
            raise ValueError('Reserved block')
        pairs = []
        for _ in range(count):
            value,rank = divmod(value,self.radix)
            j = bisect_right(self.starts,rank)-1
            pairs.append((j,rank-self.starts[j]))
        return tuple(reversed(pairs))
