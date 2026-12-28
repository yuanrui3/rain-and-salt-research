"""A closed-loop lower bound for graphic height approximation."""
from math import isqrt
from hashlib import sha256
from normal_field_proof import HERE,S,Box,Jet,box,raw,report
import ice

PLAN='9bee367d9b9b291c5cde3ca70e154c012e15cfcda24b1cf627a88328ea72f07d'
H=S//4096
CAP=3*S//2
SCALE=box(-.14)*.7
MODEL=ice.load_model()

def panel(mid,deriv):
    d=deriv.hi-deriv.lo
    h=Box(H,H)
    return mid*h+Box(-d,d)*h*h/8

def clip(t):
    def clamp(z):
        return max(-CAP,min(CAP,z))
    return Box(clamp(t.lo),clamp(t.hi))

def gradient(b,d):
    if b.lo>CAP or b.hi<-CAP:
        return box(0)
    if b.lo<=-CAP or b.hi>=CAP:
        return Box(min(0,d.lo),max(0,d.hi))
    return d

def coordinates(axis,centre,fixed,r):
    a=Box(centre-r,centre+r)
    b=Box(fixed,fixed)
    u,v=(a,b) if axis==0 else (b,a)
    return Jet(u,box(1),box(0)),Jet(v,box(0),box(1))

def edges():
    low,high=7*S//64,9*S//64
    for axis,sign,fixed in [(0,1,low),(1,1,high),(0,-1,high),(1,-1,low)]:
        for i in range(128):
            yield axis,sign,low+i*H+H//2,fixed

def integral(mode):
    total=box(0)
    count=0
    for axis,sign,centre,fixed in edges():
        def get(r):
            return raw(0,.7,mode,coordinates(axis,centre,fixed,r),MODEL)[axis]
        mid=get(0).value
        wide=get(H//2)
        assert wide.value.lo<=mid.lo<=mid.hi<=wide.value.hi
        count+=int(wide.value.lo<=-CAP or wide.value.hi>=CAP)
        deriv=gradient(wide.value,(wide.u,wide.v)[axis])
        total+=sign*panel(clip(mid)*SCALE,deriv*SCALE)
    return total,count

def lower(t):
    # Perimeter 1/8. The sine of the angular separation is at least
    # delta/sqrt((1+M^2)*(1+(M+delta)^2)), increasing in delta >= 0.
    m=box(21)/100
    assert (2*SCALE*SCALE*box(1.5)*box(1.5)).hi<(m*m).lo
    d=8*max(0,t.lo,-t.hi)
    x=Box(d,d)
    z=(1+m*m)*(1+(m+x)*(m+x))
    upper=isqrt(z.hi*S)+1
    return d,d*S//upper

def main():
    assert __debug__ and sha256((HERE/'NormalFieldBoundaryPlan.md').read_bytes()).hexdigest()==PLAN
    print('field circulation possible_clips slope_lower angle_lower_rad')
    for name in ('reference','neural'):
        t,k=integral(name)
        a,b=lower(t)
        print(name,report(t),k,*(f'0.{v*10**12//S:012d}' for v in (a,b)),flush=True)

if __name__=='__main__':
    main()
