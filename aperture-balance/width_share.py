"""Rigorous intensity shares from cross-view ratio ceilings on one detector patch."""
from pathlib import Path
from fractions import Fraction as F
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from width_cut import c,box,coarse,certify,bounds,direct


def ceilings():
    av,ah,at=c.projection(c.A,box(None))
    bv,bh,bt=c.projection(c.B,box(F(2)))
    assert 0<at[0]<=at[1]<bt[0]<=bt[1]
    vals=(av,bv,ah,bh)
    assert min(certify(*map(coarse,vals),F(0),F(1)))>0
    vals=[tuple(F(x,c.S) for x in pair) for pair in vals]
    va,vb,ha,hb=vals
    corner=va[0],vb[1],ha[1],hb[0]
    step=F(1,10**9)
    for n in (0,1,2,4,8):
        u=F(n,16)
        raw=bounds(*vals,u,u)[1]
        top=-((-raw)//step)*step
        assert direct(*corner,u,top)<=0 and direct(*corner,u,top-step)>0
        yield u,top


def shares(need,full,rest):
    assert full>rest>=1 and full>need>1
    if need<=rest:
        return F(0),F(0)
    b=(need-rest)/(full-rest)
    a=1-rest*(1-b)/need
    assert b*full+(1-b)*rest==need and b*full/need==a
    # Independent form, inverse ratio bounded below in B/A.
    assert a==(1/rest-1/need)/(1/rest-1/full)
    assert 0<b<a<1
    step=F(1,10000)
    for t in ((b//step)*step,b-step):
        assert t*full+(1-t)*rest<=need
    return b,a


def rows():
    path=Path(__file__).resolve().parents[1]/'cross-view/bounds.txt'
    thresholds={}
    for line in path.read_text().splitlines()[1:]:
        key,nm,n,l,r,*angles=line.split()
        if nm=='700':
            assert n=='294' and l==r and tuple(map(int,angles))==c.A+c.B
            assert key not in thresholds
            thresholds[key]=F(19,21)*(1+F(l))/(1-F(l))
    assert list(thresholds)==['S1','S2','S3']
    tops=dict(ceilings())
    full=tops.pop(0)
    print('zero ceiling billionths',full*10**9)
    for u,raw in tops.items():
        pairs=[shares(t,full,max(F(1),raw)) for t in thresholds.values()]
        yield u,raw,pairs


def check():
    assert __debug__
    for u,top,pairs in rows():
        print('u',u,'ceiling billionths',top*10**9,'B,A per 10000',
              [(b*10000//1,a*10000//1) for b,a in pairs])


if __name__=='__main__':
    check()
