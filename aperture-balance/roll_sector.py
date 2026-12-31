"""Fixed angular-sector arithmetic on the previously reported A/B pair."""
from fractions import Fraction as F
from pathlib import Path
from math import radians,cos,sin,hypot,sqrt
import sys

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'receiver'))
import cone as c


def box(roll):
    # Bearing = 180 + t. A straddles the minimum of cosine.
    low,high=F(2029,1000),F(203,100)
    span=F(1,20)
    a,b=(-span,span) if roll is None else (45-span-roll,45+span+roll)
    assert -1<a<b<90 and low<high<F(41,20)
    radial=c.sin(low)[0],c.sin(high)[1]
    z=c.cos(high)[0],c.cos(low)[1]
    cx=c.cos(max(-a,b))[0],c.S if a<0 else c.cos(a)[1]
    sy=c.sin(a)[0],c.sin(b)[1]
    return c.neg(c.mul(radial,cx)),c.neg(c.mul(radial,sy)),z


def bracket(view,roll,k):
    v,h,_=c.projection(view,box(roll))
    return c.denominator(1,v[0],h[1],False),c.denominator(k,v[1],h[0],True)


def central(view,angle,k):
    theta,phi=map(radians,view)
    alpha,beta=radians(2.0295),radians(angle)
    radial=cos(alpha)*sin(theta)+sin(alpha)*cos(beta)*cos(theta)
    tangent=sin(alpha)*sin(beta)
    x=radial*cos(phi)-tangent*sin(phi)
    y=radial*sin(phi)+tangent*cos(phi)
    z=cos(alpha)*cos(theta)-sin(alpha)*cos(beta)*sin(theta)
    assert abs(hypot(x,y,z)-1)<1e-14
    h=((z+sqrt(.75))/hypot(x+.5,y,z+sqrt(.75)))**2
    width=k/2048
    return (1-h+width*h)**2*(z+sqrt(z*z+width*(1-z*z)))


def check():
    assert __debug__ and c.N==2048 and c.A==(45,0) and c.B==(70,60)
    ratios={}
    for line in (root/'cross-view'/'bounds.txt').read_text().splitlines()[1:]:
        key,nm,count,l,r,*angles=line.split()
        if nm!='700':
            continue
        assert count=='294' and l==r and tuple(map(int,angles))==c.A+c.B
        assert key not in ratios
        ratios[key]=(1+F(l))/(1-F(l))
    assert list(ratios)==['S1','S2','S3']
    for k in (1,2):
        av,au=bracket(c.A,None,k)
        for d in (F(1,4),F(1,2),F(1),F(2)):
            bv,bu=bracket(c.B,d,k)
            lo,hi=F(bv,au),F(bu,av)
            for width in {1,k}:
                center=central(c.B,225,width)/central(c.A,180,width)
                assert lo<center<hi
            labels=''.join('Y' if 21*lo>19*r and 19*hi<21*r else '?' for r in ratios.values())
            print(k,d,lo*10**6//1,-((-hi*10**6)//1),labels)
    print('central ratio',central(c.B,225,1)/central(c.A,180,1))


if __name__=='__main__':
    check()
