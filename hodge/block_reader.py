"""Direct texel fetch and independent angular reconstruction."""
from math import sin,cos,hypot,isfinite
from struct import unpack_from


def fetch(texture,x,y,channel):
    if not 0<=x<20 or not 0<=y<16 or channel not in (0,1) or len(texture)!=336:
        raise ValueError('address')
    base = 16*(1+(y//4)*5+x//4)+8*channel
    a,b = texture[base:base+2]
    offset = 3*(4*(y%4)+x%4)
    j = base+2+offset//8
    k = ((texture[j]+(texture[j+1]*256 if offset%8>5 else 0))>>(offset%8))&7
    if k<2:
        v = (a,b)[k]/255
    elif a<=b and k>=6:
        v = k-6
    else:
        intervals = 7 if a>b else 5
        v = (a+(b-a)*(k-1)/intervals)/255
    lo,hi = (unpack_from('<f',texture,p+4*channel)[0] for p in (0,8))
    if not isfinite(lo) or not isfinite(hi) or hi<lo:
        raise ValueError('bounds')
    return (1-v)*lo+v*hi


def site(blob,mode,origin,i):
    if len(blob)!=672 or not 0<=i<221:
        raise ValueError('size or site')
    x,y = divmod(i,13)
    u,v = [tuple(fetch(t,x+origin[0],y+origin[1],c) for c in (0,1))
           for t in (blob[:336],blob[336:])]
    def lift(w):
        r = hypot(*w)
        scale = -sin(r)/r if r else -1.
        return w[0]*scale,w[1]*scale,cos(r)
    if mode=='Chart':
        return lift(u),lift(v)
    def branch(sign):
        if mode=='Linear':
            return lift((u[0]+sign*v[0],u[1]+sign*v[1]))
        if mode!='Arc':
            raise ValueError('mode')
        # Longitude frame parallel transported along the meridian of u.
        r = hypot(*u)
        if not r:
            return lift((sign*v[0],sign*v[1]))
        a,b = -u[0]/r,-u[1]/r
        x,y,z = lift((sign*v[0],sign*v[1]))
        along,cross = a*x+b*y,a*y-b*x
        radial = along*cos(r)+z*sin(r)
        return a*radial-b*cross,b*radial+a*cross,z*cos(r)-along*sin(r)
    return branch(-1),branch(1)
