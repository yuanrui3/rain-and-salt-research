"""Dense fixed-width index for a pair of marked clipped transfers."""
from marked import counts


def start(n,d):
    return (n+1)**2-int(n==1)+d*(4*d*d-1)//3-int(d>=2)


def decode(n,rank):
    if type(n)!=int or n<0 or type(rank)!=int or not 0<=rank<counts(n)[1]:
        raise ValueError('invalid cap or rank')
    if rank<=n:
        return (0,0,rank,n+1,n+1)
    if rank<start(n,0):
        c,t = divmod(rank-n-1,n+1)
        return (0,0,c,t,n+1)
    lo,hi = 0,n
    while hi-lo>1:
        mid = (lo+hi)//2
        if start(n,mid)<=rank:
            lo = mid
        else:
            hi = mid
    k = rank-start(n,lo)
    k += int(lo==1 and k>=4)
    left,right = divmod(k,2*lo+1)
    a,w,c = (left+1)//2,n-lo,right//2
    return a,w,c,a if left%2 else 0,n+1 if right%2 else a+w


def endpoint(n,record,x):
    if type(x)!=int or not 0<=x<=n:
        raise ValueError('invalid initial level')
    a,w,c,t,u = record
    v = c+min(w,max(x-a,0))
    return v,v+int(t<=x<u)


def encode(n,pair):
    if type(n)!=int or n<0 or not isinstance(pair,tuple) or len(pair)!=2:
        raise ValueError('invalid input')
    if any(not isinstance(v,tuple) or len(v)!=n+1 or
           any(type(x)!=int or not 0<=x<=n for x in v) for v in pair):
        raise ValueError('invalid levels')
    f,g = pair
    c,w = f[0],f[-1]-f[0]
    if w<0:
        raise ValueError('decreasing')
    if w==0:
        t = next((i for i in range(n+1) if g[i]!=f[i]),n+1)
        rank = c if t>n else n+1+c*(n+1)+t
    else:
        a = next(i for i in range(n+1) if f[i]>c)-1
        d = n-w
        left = 2*a-int(a>0 and f[0]==g[0])
        right = 2*c+int(g[-1]>f[-1])
        k = left*(2*d+1)+right
        rank = start(n,d)+k-int(d==1 and k>4)
    record = decode(n,rank)
    if any(endpoint(n,record,i)!=v for i,v in enumerate(zip(f,g,strict=True))):
        raise ValueError('infeasible response')
    return rank


def main():
    for n in [*range(1,13),16,255]:
        a,b = counts(n)
        bits = (b-1).bit_length()
        print(n,b,a,b-a,bits,(bits+7)//8,2**bits-b)


if __name__=='__main__':
    main()
