"""Analytic consequences of the all-pairs sign. Exact comparisons outside a gap."""
from pathlib import Path
from fractions import Fraction as F
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from width_slope import box,c,coarse,certify,bounds


def direct(a,b,h,g,u,limit):
    # Test (1-g+ug)^2 (b+sqrt(B)) - limit (1-h+uh)^2 (a+sqrt(A)).
    # Return sign without evaluating either square root.
    x=(1-g+u*g)**2
    y=limit*(1-h+u*h)**2
    delta=x*b-y*a
    p=x*x*(b*b+u*(1-b*b))
    q=y*y*(a*a+u*(1-a*a))
    if delta<0:
        delta,p,q,orientation=-delta,q,p,-1
    else:
        orientation=1
    # Now sign of delta+sqrt(p)-sqrt(q), with nonnegative delta.
    w=q-p-delta*delta
    if w<0:
        return orientation
    evidence=4*delta*delta*p-w*w
    return orientation*((evidence>0)-(evidence<0))


def check():
    assert __debug__
    av,ah,at=c.projection(c.A,box(None))
    bv,bh,bt=c.projection(c.B,box(F(2)))
    assert 0<at[0]<=at[1]<bt[0]<=bt[1]
    vals=(av,bv,ah,bh)
    grid=[coarse(x) for x in vals]
    assert min(certify(*grid,F(0),F(1)))>0
    exact=[tuple(F(x,c.S) for x in pair) for pair in vals]
    va,vb,ha,hb=exact
    worst=(va[1],vb[0],ha[0],hb[1])
    best=(va[0],vb[1],ha[1],hb[0])
    lo,hi=bounds(*exact,F(1,2048),F(1,1024))
    assert F('1.047257')<lo<hi<F('1.062438')
    data=Path(__file__).resolve().parents[1]/'cross-view/bounds.txt'
    keys=[]
    for line in data.read_text().splitlines()[1:]:
        key,nm,count,l,r,*angles=line.split()
        if nm!='700':
            continue
        assert l==r and count=='294' and tuple(map(int,angles))==c.A+c.B
        keys.append(key)
        R=(1+F(l))/(1-F(l))
        threshold=R*F(19,21)
        assert threshold>1 and direct(*worst,F(0),threshold)>0
        assert direct(*best,F(0),R*F(21,19))<0
        assert direct(*best,F(1),threshold)<0
        low,high=F(0),F(1)
        for tag in (0,1):
            left,right=F(0),F(1)
            for _ in range(20):
                mid=(left+right)/2
                q=bounds(*exact,mid,mid)[tag]
                if (q>threshold if tag==0 else q>=threshold):
                    left=mid
                else:
                    right=mid
            if tag==0:
                low=left
            else:
                high=right
        assert F(1,1024)<low<high<1
        assert direct(*worst,low,threshold)>0 and direct(*best,high,threshold)<0
        print(key,'per 2^20',int(low*2**20),int(high*2**20),'millionths',
              low*10**6//1,-((-high*10**6)//1))
    assert keys==['S1','S2','S3']


if __name__=='__main__':
    check()
