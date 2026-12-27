"""Direct indexing of all signed doses without a lookup table."""
from marked_dose import size


def tri(i):
    return i*(i+1)//2


def sq(i):
    return i*(i+1)*(2*i+1)//6


def prefix(n,t,u):
    # Starts with u strictly smaller. The constant prefix, u=n+1, is last.
    return sq(u-1)+(t-1)*tri(u-1)


def begin(n,t):
    return n+1+(tri(n)+1)*sq(t-1)+(n+sq(n)-tri(n))*tri(t-1)


def search(k,limit,offset):
    lo,hi = 1,limit+1
    while hi-lo>1:
        m = (hi+lo)//2
        if offset(m)<=k:
            lo = m
        else:
            hi = m
    return lo


def decode(n,k):
    if type(n)!=int or n<0 or type(k)!=int or not 0<=k<size(n):
        raise ValueError('invalid index')
    if k<=n:
        return (k,)
    t = search(k,n,lambda j:begin(n,j))
    c,k = divmod(k-begin(n,t),prefix(n,t,n+1)+n+t)
    u = search(k,n+1,lambda j:prefix(n,t,j))
    a,r = divmod(k-prefix(n,t,u),t+u-1)
    return c,n-t+1,n-u+1,a,r+1-u


def encode(n,desc):
    if type(n)!=int or n<0 or type(desc)!=tuple or any(type(v)!=int for v in desc):
        raise ValueError('bad input')
    if len(desc)==1 and 0<=desc[0]<=n:
        return desc[0]
    if len(desc)==5:
        c,h,w,a,s = desc
        if (1<=h<=n and 0<=c<=n-h and 0<=w<=n and
                0<=a<=(n-w if w else 0) and w-n<=s<=n-h):
            t,u = n-h+1,n-w+1
            return begin(n,t)+c*(prefix(n,t,n+1)+n+t)+prefix(n,t,u)+a*(t+u-1)+s+u-1
    raise ValueError('unreachable descriptor')


if __name__=='__main__':
    for n in (0,1,2,7,16,255,1023,65535):
        bits = (size(n)-1).bit_length()
        print(n,size(n),bits,(bits+7)//8,(-bits)%8,2**bits-size(n))
