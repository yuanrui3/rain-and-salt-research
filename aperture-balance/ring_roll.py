"""Constructive ratios at sixteen detector rolls. No exclusion test."""
from fractions import Fraction as F
from pathlib import Path
from math import cos, sin, pi

import numpy as np
from roll import cone, endpoints, BASE, readings
from verify import ring, projection


def rotated(g,j):
    # Rotate the offset vector directly before applying the second view basis.
    theta = j*pi/8
    c,s = cos(theta),sin(theta)
    points = ring(g)
    turned = [(x*c-y*s,x*s+y*c,z) for x,y,z in points]
    if g and j==4:
        assert turned[1][1]>0 and abs(turned[1][0])<1e-14
    width = np.linspace(0,1,2049)[:,None]
    def denominator(view,rays):
        z,h,_ = np.array([projection(view,v) for v in rays]).T
        return (1-h+h*width)**2*(z+np.sqrt(z*z+width*(1-z*z)))
    return max(1.,float((denominator(cone.B,turned)/denominator(cone.A,points)).max()))


def scan(g):
    rays = list(cone.rays(g))
    left,right = ([cone.projection(view,w) for w in rays] for view in (cone.A,cone.B))
    assert max(t[1] for _,_,t in left)<min(t[0] for _,_,t in right)
    # Always keep the centre fixed.
    perms = [[0]+[(i+j)%16+1 for i in range(len(rays)-1)] for j in range(16)]
    best = [F(1)]*16
    for k in range(cone.N+1):
        a = [cone.denominator(k,v[1],h[0],True) for v,h,_ in left]
        b = [cone.denominator(k,v[0],h[1],False) for v,h,_ in right]
        for j,perm in enumerate(perms):
            for p,i in zip(a,perm):
                if b[i]*best[j].denominator>p*best[j].numerator:
                    best[j] = F(b[i],p)
    same,opposite,free = endpoints(g,False)
    assert (best[0],best[8])==(same,opposite) and max(best)<=free
    if not g:
        assert best==[1]*16
    for j,x in enumerate(best):
        assert abs(float(x)-rotated(g,j))<1e-9
    return best


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    witnesses = {g:scan(g) for g in cone.RADII}
    ratios = readings((BASE.parent/'cross-view'/'bounds.txt').read_text(encoding='ascii'))
    report = []
    for g,values in witnesses.items():
        for j,x in enumerate(values):
            names = [name for name,r in ratios.items() if 21*x>19*r]
            if g!=F(41,20):
                assert not names
                continue
            v = x*10**6//1
            digits = f'{v//1000000}.{v%1000000:06d}'
            label = ','.join(names) or '-'
            report.append(f'| {j*22.5:g}° | {digits} | {label} |')
    text = Path(__file__).with_name('Ring.md').read_text(encoding='utf-8')
    assert report==[row for row in text.splitlines() if row.startswith('| ') and '°' in row]
    print('PASS 48 constructive comparisons and 16 reported rows')
