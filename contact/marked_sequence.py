"""Count complete endpoint functions for k internal signed doses."""
from marked_dose import size
from marked import counts


def shapes(n,k):
    s = [1]+[n-w+1 for w in range(1,n+1)]
    for _ in range(k):
        s = [1]+[sum(v*(2*n-w-h+1) for w,v in enumerate(s)) for h in range(1,n+1)]
    return s


def aggregate(n,k):
    t = n*(n+1)//2
    q = n*(n+1)*(2*n+1)//6
    a,b = t+1,n+q-t
    for _ in range(k):
        a,b = 1+t*a+n*b,n+(q-t)*a+(t-n)*b
    return a,b


def main():
    for n in (1,2,16,255,65535):
        ordinary = counts(n)[0]
        assert sum(aggregate(n,0))==ordinary and sum(aggregate(n,1))==size(n)
        for k in (0,1,2,3,4,8,16,64):
            a,b = aggregate(n,k)
            if n<=16 or (n==255 and k<=4):
                s = shapes(n,k)
                assert a==sum(s) and b==sum((n-w)*v for w,v in enumerate(s))
            print(n,k,(a+b-1).bit_length(),(ordinary**(k+1)-1).bit_length())


if __name__=='__main__':
    main()
