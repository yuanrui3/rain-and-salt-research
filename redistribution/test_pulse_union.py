"""Independent exact probability grid and direct membership on original fragments."""
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pulse_union import rank
from pulse_pair import rank as single


def grid(w,eta):
    d=lcm(*(F(x).denominator for x in (*w,eta)))
    for raw in product(*(range(d+1) if x else (0,) for x in w)):
        if sum(raw)!=d:
            continue
        q=tuple(F(n,d) for n in raw)
        if sum(abs(x-y) for x,y in zip(q,w))<=2*eta:
            yield q


def verify(w,rows,domain,back,eta):
    args=(domain,back,600,eta)
    got=rank(w,rows,*args)
    lo,hi=domain
    points={F(lo),F(hi),F(0)}
    for row in rows:
        for parts in row:
            for a,b in parts:
                points.update(F(t) for t in (a,b) if lo<=t<=hi)
    cuts=sorted(points)
    gaps={a:(a+b)/2 for a,b in zip(cuts,cuts[1:])}

    def direct(t,q):
        scores={0:0}
        for i,row in enumerate(rows,1):
            if back[i-1]<600:
                scores[i]=sum(m if any(a<=t<=b for a,b in spans) else -m
                              for m,spans in zip(q,row))
        winner=min(scores,key=lambda i:(-scores[i],i!=0,back[i-1],i))
        return winner,scores

    issued,scores=direct(0,w)
    candidates=list(grid(w,eta))
    assert w in candidates
    top={i:None for i in scores if i!=issued}
    stable=True
    for t,q in product(points|set(gaps.values()),candidates):
        winner,v=direct(t,q)
        stable &= winner==issued
        for i in top:
            delta=v[i]-v[issued]
            if top[i] is None or top[i]<delta:
                top[i]=delta
    assert got[:3]==(issued,stable,max([0]+list(top.values()))),(got,top,rows)
    assert set(got[3])==set(top)
    for i,(d,t,side) in got[3].items():
        assert d==top[i] and side in ('point','right') and t in points
        z=t if side=='point' else gaps[t]
        assert any((lambda v:v[i]-v[issued])(direct(z,q)[1])==d for q in candidates)

    def fragment(parts):
        return tuple(chunk for a,b in reversed(parts) for chunk in
                     (((F(a)+b)/2,b),(a,(F(a)+b)/2),(b,b),(b,b)))
    changed=[[fragment(parts) for parts in row] for row in rows]
    assert got==rank(w,changed,*args)
    if min(w)>0 and all(len(p)<=1 and all(lo<=a<=b<=hi for a,b in p)
                        for r in rows for p in r):
        old=[[p[0] if p else None for p in row] for row in rows]
        assert single(w,old,*args)==got
    return got


def suite():
    full=((-1,1),)
    empty=()
    point=((0,0),)
    half=((-1,0),)
    split=((-1,F(-1,2)),(F(1,2),1))
    messy=((1,2),(-2,-1),(-4,-3),(0,0),(-1,0),(-1,0))
    chain=((0,1),(-1,0),(F(-1,2),F(1,2)),(0,0))
    rows=(((full,empty,point),(point,full,empty)),
          ((half,point,empty),(((0,1),),half,full)),
          ((split,chain,empty),(messy,split,point)),
          ((full,full,full),(full,full,full)),
          ((empty,empty,empty),(empty,empty,empty)))
    n=0
    for menu,w,domain,back,eta in product(rows,((F(1,2),F(1,4),F(1,4)),(F(1,2),F(1,2),0)),
            ((-1,1),(0,0)),((589,590),(590,589),(590,590),(600,599),(601,600)),(0,F(1,4),1)):
        verify(w,menu,domain,back,eta)
        n+=1
    for bad in (((3,2),),((0,-1),)):
        try:
            rank((1,),((empty,),(bad,)),(-1,1),(590,600),600,0)
        except ValueError:
            continue
        raise AssertionError("accepted reversed fragment")
    print("PASS",n,"joint checks and fragment transformations, two malformed controls")


if __name__=='__main__':
    assert __debug__
    suite()
