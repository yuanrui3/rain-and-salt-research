"""Recover the table via clamped corners and the dot product of opposite slopes."""
from fractions import Fraction as F
from math import sqrt
from pathlib import Path

from report_response import load_model, contract
from test_chord import corners

HERE = Path(__file__).resolve().parent


def maximize(d,rate,rough):
    candidates = {F(0),d}
    if rate>0 and 3/rate<=d:
        candidates.add(3/rate)
    return max(corners(t,rate,rough) for t in candidates)


def audit(lines):
    it = iter(lines)
    src = (HERE/'response.txt').read_text().splitlines()[13:29]
    paths = contract(load_model())
    assert next(it)=='method d channel original product final benchmark probe better tie product_gain geometry_gain'
    for ix,m in enumerate(('absolute','centered')):
        x,y,r = (p[ix] for p in paths)
        for d in (F(1,1024),F(1,64),F(1,8),F(1,2)):
            for c in ('roughness','normal'):
                name,gap,channel,prev,mid,final,bench,probe,*flags = next(it).split()
                assert (name,F(gap),channel)==(m,d,c)
                refs = [v.split() for v in src if v.split()[:3]==[name,gap,channel]]
                ref, = refs
                assert prev==ref[5] and probe==ref[7]
                if c=='normal':
                    radius2 = F(441,5000)
                    ceiling = 2-2*(1-radius2)/(1+radius2)
                    old = min(ceiling,F(49,10000)*d*d*((3+2*x)**2+(3+2*y)**2))
                    p2 = min(radius2,F(49,10000)*sum(maximize(d,z,False)**2 for z in (x,y)))
                    product = min(ceiling,4*p2)
                    tightened = 2-2*(1-p2)/(1+p2)
                else:
                    ceiling = (F(33,50)-F(9,50)*(1-d))**2
                    old = min(F(33,50)**2,((66+16*r)*d/100)**2)
                    product = tightened = maximize(d,r,True)**2
                for token,n in zip((prev,mid,final,bench),(old,product,tightened,ceiling),strict=True):
                    assert abs(float(token)-sqrt(n))<=1e-13
                assert flags==[str(int(q)) for q in (tightened<ceiling,tightened==ceiling,
                                                     product<old,tightened<product)]
                assert float(probe)<=sqrt(tightened)+1e-12
    assert next(it,None) is None


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit((HERE/'chord.txt').read_text().splitlines())
    print('All clamped-corner, dot-product and archived-probe checks passed')
