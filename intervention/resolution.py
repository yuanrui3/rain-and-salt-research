"""UNORM16 source grid sweep. Count only the code gap that can straddle the bound."""
from collections import Counter

M=65535


def edge(k,n):
    # First source index assigned to a code >= k.
    if k==0:
        return 0
    if k==M+1:
        return n+1
    quotient,rem=divmod((2*k-1)*n,2*M)
    return quotient+int(rem!=0 or k%2==1)


def count(bits):
    assert 12<=bits<=24
    n=2**bits
    t=n//4096
    assert 16*n//M==t and 16*n>t*M
    # A code gap g implies source distance in [(g-1)n/M,(g+1)n/M].
    # Thus g <= 15 always passes, and g >= 17 always fails.
    edges=[edge(k,n) for k in range(M+2)]
    shapes=Counter((edges[k+1]-edges[k],edges[k+16]-edges[k],edges[k+17]-edges[k+16])
                   for k in range(M-15))
    fp=mixed=forced=deferred=0
    for (w,d,v),freq in shapes.items():
        # First index offset u in [0,w). Second offset z in [0,v).
        # Source passes iff z <= t+u-d.
        ok=sum(max(0,min(v,1+t+u-d)) for u in range(w))
        bad=w*v-ok
        mult=2*freq
        fp+=mult*ok
        if ok and bad:
            mixed+=mult*w*v
            deferred+=mult*ok
            forced+=mult*min(ok,bad)
    total=(n+1)**2
    passes=(n+1)*(2*t+1)-t*(t+1)
    return total,passes,fp,0,mixed,forced,deferred


if __name__=='__main__':
    for b in range(12,25):
        row=count(b)
        print(b,*row,format(row[-1]/row[1],'.6%'))
