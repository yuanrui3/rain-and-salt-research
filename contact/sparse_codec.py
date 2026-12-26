"""Dense ranks for full transfer tuples with an explicit fallback."""
from collections import Counter
from math import comb
from recovery_window import size, index, decode


def location_rank(m,locations):
    result = start = 0
    for j,x in enumerate(locations):
        left = len(locations)-j-1
        result += sum(comb(m-i-1,left) for i in range(start,x))
        start = x+1
    return result


def positions(m,j,r):
    result = []
    for i in range(m):
        if not j:
            break
        width = comb(m-1-i,j-1)
        if r<width:
            result.append(i)
            j -= 1
        else:
            r -= width
    assert not j and not r
    return result


class Sparse:
    def __init__(self,m,k,M):
        if (any(type(i) is not int for i in (m,k,M)) or
                m<1 or M<1 or k<0 or 2*k>=m):
            raise ValueError('Need positive alphabet and strict majority')
        self.m,self.k,self.M = m,k,M
        self.groups = [comb(m,j)*(M-1)**j for j in range(k+1)]
        self.block = sum(self.groups)
        self.total = M*self.block

    def encode(self,row):
        if len(row)!=self.m or any(type(x) is not int or not 0<=x<self.M for x in row):
            raise ValueError('Invalid site tuple')
        common,freq = Counter(row).most_common(1)[0]
        j = self.m-freq
        if j>self.k:
            rank = 0
            for v in row:
                rank = rank*self.M+v
            return False,rank
        locations = [i for i,v in enumerate(row) if v!=common]
        local = location_rank(self.m,locations)
        for i in locations:
            local = local*(self.M-1)+row[i]-(row[i]>common)
        return True,common*self.block+sum(self.groups[:j])+local

    def decode(self,sparse,rank):
        if (type(sparse) is not bool or type(rank) is not int or
                not 0<=rank<(self.total if sparse else self.M**self.m)):
            raise ValueError('Invalid tagged rank')
        if not sparse:
            row = []
            for _ in range(self.m):
                rank,d = divmod(rank,self.M)
                row.append(d)
            return tuple(reversed(row))
        common,r = divmod(rank,self.block)
        for j,length in enumerate(self.groups):
            if r<length:
                break
            r -= length
        loc,digits = divmod(r,(self.M-1)**j)
        row = [common]*self.m
        for i in reversed(positions(self.m,j,loc)):
            digits,v = divmod(digits,self.M-1)
            row[i] = v+(v>=common)
        return tuple(row)

    def bits(self,sparse):
        return 1+((self.total if sparse else self.M**self.m)-1).bit_length()


def compose(cap,m,k,first,second):
    codec = Sparse(m,k,size(cap))
    a,b = codec.decode(*first),codec.decode(*second)
    return codec.encode(tuple(index(decode(cap,x).then(decode(cap,y))) for x,y in zip(a,b)))


def pack_records(codec,records,aligned=False):
    """Little-endian tag and rank, with optional per-record byte padding."""
    data = bytearray()
    buffer = used = 0
    for flag,rank in records:
        codec.decode(flag,rank)
        buffer |= ((rank<<1)|int(flag))<<used
        used += codec.bits(flag)
        if aligned:
            used += (-used)%8
        while used>=8:
            data.append(buffer&255)
            buffer >>= 8
            used -= 8
    if used:
        data.append(buffer)
    return bytes(data)


def unpack_records(codec,data,n,aligned=False):
    if type(n) is not int or n<0:
        raise ValueError('Invalid record count')
    cursor = used = buffer = 0
    records = []
    for _ in range(n):
        if not used:
            if cursor==len(data):
                raise ValueError('Truncated tag')
            buffer = data[cursor]
            cursor += 1
            used = 8
        flag = bool(buffer&1)
        bits = codec.bits(flag)
        while used<bits:
            if cursor==len(data):
                raise ValueError('Truncated rank')
            buffer |= data[cursor]<<used
            used += 8
            cursor += 1
        rank = (buffer&((1<<bits)-1))>>1
        codec.decode(flag,rank)
        records.append((flag,rank))
        buffer >>= bits
        used -= bits
        if aligned:
            if buffer:
                raise ValueError('Nonzero alignment padding')
            used = 0
    if cursor!=len(data) or buffer:
        raise ValueError('Excess data or nonzero final padding')
    return records
