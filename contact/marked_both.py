"""One boundary, three choices of action."""
from itertools import product
from marked import counts,ramp,CAPS


def total(n):
    if n<2:
        return (1,5)[n]
    m = n-1
    return 2*n*n+4*n+1+9*m*(m+1)*(2*m+1)//6+3*m*(m+1)-m-2


def positive_constants(n,c):
    if c<n:
        for t in range(n+1):
            if n==1 and t:
                continue
            p = ramp(n,t-1,1,0) if t else (0,)*(n+1)
            yield p,ramp(n,int(t>0),1,c)


def reflect(n,r):
    return tuple(n-x for x in r[::-1])


def witnesses(n):
    for c in range(n+1):
        yield (0,)*(n+1),(c,)*(n+1)
        yield from positive_constants(n,c)
        for p,s in positive_constants(n,n-c):
            yield reflect(n,p),reflect(n,s)
        if 0<c<n:
            yield (1,)*(n+1),ramp(n,0,2,c-1)
    for w in range(1,n+1):
        d = n-w
        for a,c in product(range(d+1),repeat=2):
            for l,r in product((0,1,2),repeat=2):
                if (l==1 and not a) or (l==2 and not c):
                    continue
                if (r==1 and a==d) or (r==2 and c==d):
                    continue
                if int(l!=0)+int(r!=0)>d:
                    continue
                p = ramp(n,a-(l==1),w+(l==1)+(r==1),int(l==2))
                s = ramp(n,int(l==1),w+(l==2)+(r==2),c-(l==2))
                yield p,s


def main():
    for n in CAPS:
        a,b = counts(n)
        v = total(n)
        print(n,a,b,v,*[(x-1).bit_length() for x in (a,b,v,a**3)])


if __name__=='__main__':
    main()
