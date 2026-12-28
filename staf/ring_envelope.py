"""Enclose two signs of a shared axis after dividing by vertical brightness."""
from fractions import Fraction as Q
from pathlib import Path
import runpy
import numpy as np
from ring_gap import power,threshold
from ring_bands import upper,CUTS

END = Q(101,1000)
SQ = power(Q(10),1,2)
SCALE = 10**15


def edge(t,k,first):
    p,q = (21,2) if first else (32,9)
    w = power((3+t)/SQ[0 if first else 1],p,q)[int(first)]
    val = (4+3*t)*(3+5*k*w)/(5*(3+5*k))
    floor = int(val*SCALE)
    return floor+int(first)


def limits(a,b,first):
    if first:
        z2 = max(Q(99,100),1/(1+2*b*b))
        k = power(z2,21,4)[0]
        return edge(b,k,True),edge(-a,k,True)
    k = power(1/(1+a*a),16,9)[1]
    return edge(a,k,False),edge(-b,k,False)


def verify(shader,tab,first):
    n = len(tab)
    s = (np.arange(n)+.5)*float(END)/n
    mask = s*s<=1/99
    s = s[mask]
    bounds = np.array(tab)[mask]/SCALE
    max_other = np.sqrt(np.maximum(0,1/99-s*s))
    if first:
        max_other = np.minimum(s,max_other)
    for other in (np.zeros_like(s),max_other):
        z = 1/np.sqrt(1+s*s+other*other)
        for p in ((10.5,16) if first else (9/8,32/9)):
            r = np.full_like(s,np.sqrt(2/(2+p)))
            data = np.stack([s*z,other*z,z,r],axis=1)
            normalized = shader(data)[:,:2]/(z*(.3+.5*z**p))[:,None]
            margin = bounds-normalized if first else normalized-bounds
            assert margin.min()>=-1e-11


def solve(n,shader):
    grid = [END*i/n for i in range(n+1)]
    smooth,rough = [[limits(a,b,first) for a,b in zip(grid,grid[1:])]
                    for first in (True,False)]
    verify(shader,smooth,True)
    verify(shader,rough,False)
    # Compare fractions by exact integer products, including reversed orientation.
    best,den = 0,1
    for u,v in smooth:
        for a,b in rough:
            for x,y in ((a,b),(b,a)):
                num,div = (u,x) if u*y<=v*x else (v,y)
                if num*den>best*div:
                    best,den = num,div
    cap = Q(best,den)
    prior = max(upper(a,b) for a,b in zip(CUTS[2:],CUTS[3:]))/Q(705,1000)
    total = max(cap,prior)
    assert 0<total<1
    bound = threshold((total,total),(Q(1),Q(1)))[0]
    print(n,'%.12f %.12f'%(float(cap),float(bound)),int(bound*10**10))
    return bound


if __name__=='__main__':
    shader = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))['shade']
    answers = [solve(n,shader) for n in (32,128,512)]
    assert answers==sorted(answers)
