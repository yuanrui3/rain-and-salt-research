"""Rational bounds on the synthetic ridge sign threshold and a unit-normal exception."""
from math import factorial, log, exp, sin, cos, tau, hypot, atan, tanh
from fractions import Fraction as Q
from entrant import SITES, FILM, independent, measure, sign, np

def mul(a,b):
    v=[x*y for x in a for y in b]
    return min(v),max(v)
def add(a,b):return a[0]+b[0],a[1]+b[1]
def sub(a,b):return a[0]-b[1],a[1]-b[0]
def point(a):return (a,a)
def scale(a,s):return mul(a,point(s))
def power(a,i):
    if i < 0:
        assert a[0]>0
        return power((1/a[1],1/a[0]),-i)
    assert a[0]>0
    return a[0]**i,a[1]**i

def coefficients():
    r=Q(9,20)
    low=sum(r**i/factorial(i) for i in range(23))
    t=(low,low+2*r**23/factorial(23))
    args=[point(Q(1)),t,power(t,-3)]
    out=[point(0)]*5
    for i,w in enumerate((4,-5,1)):
        d=[scale(args[i],w)]
        for j,a in enumerate(args):
            if i!=j:
                for _ in range(2):
                    d=[add(x,mul(y,a)) for x,y in zip(d+[point(0)],[point(0)]+d)]
        out=[add(a,b) for a,b in zip(out,d)]
    assert all(hi<0 for lo,hi in out[:2]) and all(lo>0 for lo,hi in out[2:])
    return t,out

def bracket(p):
    def value(q):
        a=point(0)
        for c in reversed(p):a=add(scale(a,q),c)
        return a
    l,r=Q(0),Q(2)
    assert value(l)[1]<0<value(r)[0]
    for _ in range(38):
        q=(l+r)/2
        a,b=value(q)
        if a>0:r=q
        else:
            assert b<0
            l=q
    return l,r

def exception(t,root):
    # Invented k=0.10, so the magnitude before the 0.14 scale is 5/7.
    q=root-Q(1,10000)
    def w(j,f):
        a=scale(power(t,j),q)
        u=mul(a,power(add(point(1),a),-2))
        return scale(add(point(Q(65,100)),scale(u,Q(292,100))),f)
    a,b,c=w(-3,Q(1,8)),w(1,Q(5,8)),w(0,Q(1,2))
    raw=sub(c,sub(b,a))
    chord=add(raw,scale(mul(c,mul(a,b)),Q(1,100)))
    assert raw[1]<0<chord[0]
    print('constructed q, upper raw and lower chord-sign numerator',float(q),float(raw[1]),float(chord[0]))

def sites(l,r):
    phase=np.random.default_rng(100).uniform(0,tau,4)
    ref=np.array([[independent(x,y,f,phase) for x,y in SITES] for f in FILM])
    v=measure(ref)
    stats=[]
    for i,(x,y) in enumerate(SITES):
        h=dx=dy=0.
        for j,(a,b,w) in enumerate([(3.1,1.7,.44),(-1.9,5.7,-.32),(7.9,-2.3,.18),(6.4,8.2,.26)]):
            angle=phase[j]+tau*(a*(x+8.5)/17+b*(y+6.5)/13)
            h+=3.2*w*cos(angle)
            dx+=a*w*sin(angle)/hypot(a,b)
            dy+=b*w*sin(angle)/hypot(a,b)
        k=.14*hypot(dx,dy)
        ceiling=1.38*max(abs(dx),abs(dy))
        q=exp(2*h)
        assert k>0 and ceiling<1.5 and not l<=q<=r
        a,b,_,c=[f*(1.38-.73*tanh(h+1.8*f-.9)**2) for f in FILM]
        raw=c-b+a
        normalized=raw+c*k*k*a*b
        assert (q>r)==(raw>0)
        angles=atan(k*c)-atan(k*b)+atan(k*a)
        assert (angles>0)==(normalized>0)
        assert int(sign(v[0,1,i]-v[0,0,i]))==(1 if normalized>0 else -1)
        assert int(sign(v[2,1,i]-v[2,0,i]))==(1 if raw>0 else -1)
        stats.append([q>r,(raw>0)!=(normalized>0),ceiling,k,min(abs(q-l),abs(q-r))])
    s=np.array(stats)
    print('positive flips max_component_bound min_k min_q_margin',s[:,0].sum(),s[:,1].sum(),s[:,2].max(),s[:,3].min(),s[:,4].min())
if __name__=='__main__':
    t,p=coefficients()
    l,r=bracket(p)
    print('q',l,r,float(l),float(r),'H',log(float(l))/2)
    exception(t,l)
    sites(float(l),float(r))
