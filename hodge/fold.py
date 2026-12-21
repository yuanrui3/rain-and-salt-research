"""Reversible coding of two complete quantized normal fields."""
from io import BytesIO
from math import comb,isfinite
from struct import unpack

WIDTH = 476


def lengths(codec):
    if codec not in ('Direct','Cosine','Split'):
        raise ValueError('unknown transform')
    return (220,192,13,17) if codec=='Split' else (208,204,13,17)


def take(reader,n):
    data = reader.read(n)
    if len(data)!=n:
        raise ValueError('truncated block')
    return data


def end(reader):
    if reader.read(1):
        raise ValueError('trailing bytes')


def fields(data,codec):
    reader = BytesIO(data)
    peaks,blocks = [],[]
    for n in lengths(codec)*2:
        raw = take(reader,4)
        peak, = unpack('<f',raw)
        packed = int.from_bytes(take(reader,(n+1)//2),'little')
        digits = [(packed>>(4*i))&15 for i in range(n)]
        if packed>>(4*n) or 15 in digits:
            raise ValueError('invalid digit or padding')
        if not isfinite(peak) or peak<0 or (not peak and any(x!=7 for x in digits)):
            raise ValueError('peak')
        peaks.append(raw)
        blocks.append([(x-7)%15 for x in digits])
    end(reader)
    return b''.join(peaks),blocks


def transform(x,y,mode,inverse=False):
    if mode==0:
        return x,y
    if mode in (1,2):
        sign = 1 if inverse==(mode==1) else -1
        return x,(y+sign*x)%15
    if mode==3:
        factor = 8 if inverse else 1
        return factor*(x+y)%15,factor*(x-y)%15
    raise ValueError('mode')


def mix(x,y,mode,inverse=False):
    return tuple(zip(*(transform(a,b,mode,inverse) for a,b in zip(x,y,strict=True))))


def width(n,k):
    return ((comb(n,k)*14**k-1).bit_length()+7)//8


def pack(row):
    r = v = k = 0
    for i,d in enumerate(row):
        if not 0<=d<15:
            raise ValueError('residue')
        if d:
            k += 1
            r += comb(i,k)
            v = 14*v+d-1
    return bytes([k])+(r*14**k+v).to_bytes(width(len(row),k),'little')


def read(reader,n):
    k = take(reader,1)[0]
    if k>n:
        raise ValueError('count')
    code = int.from_bytes(take(reader,width(n,k)),'little')
    r,v = divmod(code,14**k)
    if r>=comb(n,k):
        raise ValueError('rank')
    row = [0]*n
    i = n-1
    for j in range(k,0,-1):
        while comb(i,j)>r:
            i -= 1
        r -= comb(i,j)
        v,d = divmod(v,14)
        row[i] = d+1
        i -= 1
    if r or v:
        raise ValueError('residue rank')
    return row


def encode(data,codec,modes):
    if modes not in (1,3,4):
        raise ValueError('mode count')
    peaks,blocks = fields(data,codec)
    payload = bytearray(peaks)
    tag = 0
    for j in range(4):
        def candidate(mode):
            a,b = mix(blocks[j],blocks[j+4],mode)
            encoded = pack(a)+pack(b)
            return len(encoded),mode,encoded
        _,mode,out = min(map(candidate,range(modes)))
        tag |= mode<<(2*j)
        payload.extend(out)
    raw = (bytes([tag]) if modes>1 else b'')+bytes(payload)
    return raw if len(raw)<WIDTH else data


def decode(data,codec,modes):
    if modes not in (1,3,4) or len(data)>WIDTH:
        raise ValueError('format')
    if len(data)==WIDTH:
        fields(data,codec)
        return data
    reader = BytesIO(data)
    tag = take(reader,1)[0] if modes>1 else 0
    peaks = take(reader,32)
    result = [None]*8
    for j,n in enumerate(lengths(codec)):
        mode = (tag>>(2*j))&3
        if mode>=modes:
            raise ValueError('mode unavailable')
        x,y = read(reader,n),read(reader,n)
        for i,row in zip((j,j+4),mix(x,y,mode,True),strict=True):
            packed = sum(((d+7)%15)<<(4*t) for t,d in enumerate(row))
            result[i] = peaks[4*i:4*i+4]+packed.to_bytes((n+1)//2,'little')
    end(reader)
    output = b''.join(result)
    fields(output,codec)
    return output
