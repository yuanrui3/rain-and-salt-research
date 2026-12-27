"""Ranks of transfers with an optional signed unit at one point."""
from itertools import product
from marked_both import total


def constants(n):
    return (1,4)[n] if n<2 else 2*n*n+4*n


def start(n,d):
    if not d:
        return constants(n)
    m = d-1
    return constants(n)+1+9*m*(m+1)*(2*m+1)//6+3*m*(m+1)-m-2*int(m>=1)


def rectangles(n,d):
    pos = start(n,d)
    for l,r in product(range(3),repeat=2):
        if int(l>0)+int(r>0)>d:
            continue
        na = d+1-(l==1)-(r==1)
        nc = d+1-(l==2)-(r==2)
        yield pos,l,r,na,nc
        pos += na*nc


def decode(n,k):
    if type(n)!=int or n<0 or type(k)!=int or not 0<=k<total(n):
        raise ValueError('bad index')
    if k<=n:
        return ('none',k)
    if k<constants(n):
        size = n+1 if n>1 else 1
        v,t = divmod(k-n-1,size)
        if v<2*n:
            return ('plus',v,t) if v<n else ('minus',v-n+1,t)
        return ('both',1+k-(n+1)-2*n*size)
    lo,hi = 0,n
    while lo+1<hi:
        d = (lo+hi)//2
        if start(n,d)<=k:
            lo = d
        else:
            hi = d
    for pos,l,r,na,nc in rectangles(n,lo):
        if k<pos+na*nc:
            a,c = divmod(k-pos,nc)
            return ('ramp',n-lo,l,r,a+(l==1),c+(l==2))
    raise AssertionError('missing block')


def encode(n,rec):
    if type(n)!=int or n<0 or type(rec)!=tuple or len(rec)<2 or any(type(x)!=int for x in rec[1:]):
        raise ValueError('bad record')
    tag = rec[0]
    size = n+1 if n>1 else 1
    if tag=='ramp' and len(rec)==6:
        _,w,left,right,a,c = rec
        if 1<=w<=n:
            for pos,l,r,na,nc in rectangles(n,n-w):
                if (left,right)==(l,r):
                    i,j = a-(l==1),c-(l==2)
                    if 0<=i<na and 0<=j<nc:
                        return pos+i*nc+j
    elif tag=='none' and len(rec)==2 and 0<=rec[1]<=n:
        return rec[1]
    elif tag=='both' and len(rec)==2 and 0<rec[1]<n:
        return n+2*n*size+rec[1]
    elif tag in ('plus','minus') and len(rec)==3 and 0<=rec[2]<size:
        _,c,t = rec
        if tag=='plus' and 0<=c<n:
            return n+1+c*size+t
        if tag=='minus' and 1<=c<=n:
            return n+1+(n+c-1)*size+t
    raise ValueError('unreachable record')


def query(n,rec,x):
    if type(x)!=int or not 0<=x<=n:
        raise ValueError('bad input')
    if rec[0]=='ramp':
        _,w,l,r,a,c = rec
        y = c+min(w,max(0,x-a))
        down = (x>a or l==2) and (x<=a+w or r!=1)
        up = (x>=a or l!=1) and (x<a+w or r==2)
    else:
        tag,y = rec[:2]
        down = tag=='both' or (tag=='minus' and x<=n-rec[2])
        up = tag=='both' or (tag=='plus' and x>=rec[2])
    return y-down,y,y+up


if __name__=='__main__':
    for n in [*range(11),16,255,1023,65535]:
        count = total(n)
        bits = (count-1).bit_length()
        print(n,count,bits,2**bits-count,(bits+7)//8,(-bits)%8)
