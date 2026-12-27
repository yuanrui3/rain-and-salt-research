"""Exact counts on a dyadic roughness grid, using contiguous rounding cells."""
from bisect import bisect_right
from itertools import groupby

N=65536
T=16


def nearest(n,d):
    k,r=divmod(n,d)
    return k+int(2*r>d or (2*r==d and k%2))


def quantize(j,fmt):
    if fmt=='binary32':
        return j
    if fmt=='binary16':
        step=1<<max(0,j.bit_length()-11)
        return nearest(j,step)*step
    return nearest(j*fmt,N)


def positive_sum(n):
    return max(0,n)*(max(0,n)+1)//2


def exceeds(a,b,c,d):
    # x in [a,b), y in [c,d), y>x+T.
    def tail(z):
        return positive_sum(z-a-T-1)-positive_sum(z-b-T-1)
    return tail(d)-tail(c)


def census(fmt):
    scale=fmt if isinstance(fmt,int) else N
    q=[quantize(j,fmt) for j in range(N+1)]
    assert q==sorted(q)
    cells=[]
    start=0
    for key,items in groupby(q):
        end=start+sum(1 for _ in items)
        cells.append((key,start,end))
        start=end
    keys=[k for k,_,_ in cells]
    fp=fn=mixed=forced=passes=0
    for i,(k,a,b) in enumerate(cells):
        # Every later group outside both upper limits is above by both rules.
        stop=bisect_right(keys,max(k+scale//4096,q[min(N,b-1+T)]))
        for j in range(i,stop):
            l,c,d=cells[j]
            mult=1 if i==j else 2
            over=mult*(exceeds(a,b,c,d)+exceeds(c,d,a,b))
            under=mult*(b-a)*(d-c)-over
            assert min(under,over)>=0
            passes+=under
            if (l-k)*4096>scale:
                fp+=under
            else:
                fn+=over
            if min(over,under):
                mixed+=over+under
                forced+=min(over,under)
    assert passes==(N+1)*(2*T+1)-T*(T+1)
    return len(keys),(N+1)**2-passes,fp,fn,mixed,forced


if __name__=='__main__':
    for fmt in ('binary32','binary16',255,65535):
        print(fmt,*census(fmt))
