"""Fixed flag recovery conditional on the two stored arrays."""
from fractions import Fraction as F
from patch_certificate import save,classify,T


def encode(pairs,m,exact):
    if type(m) is not int or m not in (255,65535) or type(exact) is not bool:
        raise ValueError('Unknown format')
    cells=[]
    bits=[]
    for x,y in pairs:
        x,y=F(x),F(y)
        if not (0<=x<=1 and 0<=y<=1):
            raise ValueError('Outside normalized range')
        row=save(x,0 if exact else m),save(y,m)
        cells.append(row)
        if classify(*row)[1]<0:
            bits.append(int(abs(x-y)>T))
    buf=bytearray((len(bits)+7)//8)
    for i,v in enumerate(bits):
        buf[i//8]|=v<<(i%8)
    return cells,bytes(buf)


def decode(cells,payload):
    out=[]
    i=0
    for a,b in cells:
        flag=classify(a,b)[1]
        if flag<0:
            if i>=8*len(payload):
                raise ValueError('short message')
            flag=(payload[i//8]>>(i%8))&1
            i+=1
        out.append(flag)
    if len(payload)!=(i+7)//8 or (i%8 and payload[-1]>>(i%8)):
        raise ValueError('noncanonical length or padding')
    return out


def witnesses(a,b):
    # Find nearest and farthest corners or a common interior point.
    _,l,u=a
    _,p,q=b
    same=max(l,p)
    near=(same,same) if same<=min(u,q) else ((u,p) if u<p else (l,q))
    far=max(((l,q),(u,p)),key=lambda z:abs(z[0]-z[1]))
    for k in range(1,65):
        def inside(x,y):
            return x+(a[0]-x)/2**k,y+(b[0]-y)/2**k
        low,high=inside(*near),inside(*far)
        if abs(low[0]-low[1])<T<abs(high[0]-high[1]):
            return low,high
    return None
