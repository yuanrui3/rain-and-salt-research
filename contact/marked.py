"""Exact endpoints for a unit action placed within a clipped history."""
from itertools import product

CAPS = [*range(13),16,31,63,127,255,1023,65535]


def counts(n):
    baseline = n+1+n*(n+1)*(2*n+1)//6
    constants = (n+1)**2-int(n==1)
    ramps = n*(4*n*n-1)//3-int(n>=2)
    return baseline,constants+ramps


def ramp(n,a,w,c):
    assert min(a,w,c)>=0 and max(a,c)+w<=n
    return tuple(c+min(w,max(0,x-a)) for x in range(n+1))


def build(n):
    for c in range(n+1):
        full = ramp(n,0,0,c)
        yield (full,full),ramp(n,0,0,0),full
        if c<n:
            for t in range(n+1):
                if t and n==1:
                    continue
                pre = ramp(n,t-1,1,0) if t else ramp(n,0,0,0)
                post = ramp(n,int(t>0),1,c)
                yield (full,tuple(c+int(x>=t) for x in range(n+1))),pre,post
    for w in range(1,n+1):
        d = n-w
        for a,c in product(range(d+1),repeat=2):
            base = ramp(n,a,w,c)
            for cut,right in product(range(1+int(a>0)),range(1+int(c<d))):
                if cut+w+right>n:
                    continue
                pre = ramp(n,a-cut,w+cut,0)
                post = ramp(n,cut,w+right,c)
                hit = tuple(v+int((not cut or x>=a) and (right or x<a+w))
                            for x,v in enumerate(base))
                yield (base,hit),pre,post


def main():
    for n in CAPS:
        a,b = counts(n)
        print(n,a,b,a*a,*[(x-1).bit_length() for x in (a,b,a*a)],2*(a-1).bit_length())


if __name__=='__main__':
    main()
