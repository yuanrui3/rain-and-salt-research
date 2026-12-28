"""Outward integer enclosures of a fixed synthetic shading derivative."""
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from math import factorial
from pathlib import Path
import numpy as np
import ice

HERE=Path(__file__).resolve().parent
PLAN='8e1937f06c26c9cab5d93c3cdd51fa610008a7c0e53bfd056a60a6cc916be5be'
S=1<<160

@dataclass(frozen=True)
class Box:
    lo:int
    hi:int

    def __post_init__(self):
        assert type(self.lo) is type(self.hi) is int and self.lo<=self.hi

    def __add__(self,y):
        y=box(y)
        return Box(self.lo+y.lo,self.hi+y.hi)

    __radd__=__add__

    def __neg__(self):
        return Box(-self.hi,-self.lo)

    def __sub__(self,y):
        return self+-box(y)

    def __rsub__(self,y):
        return box(y)+-self

    def __mul__(self,y):
        y=box(y)
        products=[a*b for a in (self.lo,self.hi) for b in (y.lo,y.hi)]
        return Box(min(products)//S,-((-max(products))//S))

    __rmul__=__mul__

    def __truediv__(self,y):
        y=box(y)
        assert y.lo>0
        return self*Box(S*S//y.hi,-((-S*S)//y.lo))

def box(x):
    if isinstance(x,Box):
        return x
    if isinstance(x,np.floating):
        x=float(x)
    n,d=Fraction(x).as_integer_ratio()
    return Box(n*S//d,-((-n*S)//d))

def small(x):
    # Degree 40 at |x| <= 1. For exp, e < 3 follows by bounding
    # 1/k! by 1/2^(k-1) from k=2 onward with strict inequality at k=3.
    assert -S<=x.lo<=x.hi<=S
    terms=[box(1)]
    for j in range(1,41):
        terms.append(terms[-1]*x/j)
    return terms

def remainder(m):
    r=box(Fraction(m,factorial(41))).hi
    return Box(-r,r)

def trig(x):
    terms=small(x/32)
    s=sum(terms[1::4])-sum(terms[3::4])+remainder(1)
    c=sum(terms[0::4])-sum(terms[2::4])+remainder(1)
    for _ in range(5):
        s,c=2*s*c,c*c-s*s
    return s,c

def hyper(x):
    # Enclose exp(2x) and then tanh(x).
    e=sum(small(x/32))+remainder(3)
    for _ in range(6):
        e=e*e
    return (e-1)/(e+1)

@dataclass(frozen=True)
class Jet:
    value:Box
    u:Box
    v:Box

    def __add__(self,y):
        y=jet(y)
        return Jet(self.value+y.value,self.u+y.u,self.v+y.v)

    __radd__=__add__

    def __mul__(self,y):
        y=jet(y)
        return Jet(self.value*y.value,self.u*y.value+self.value*y.u,
                   self.v*y.value+self.value*y.v)

    __rmul__=__mul__

def jet(x):
    return x if isinstance(x,Jet) else Jet(box(x),box(0),box(0))

def compose(x,y,d):
    return Jet(y,d*x.u,d*x.v)

def tanh(x,tight=False):
    if tight:
        a,b=x.value.lo,x.value.hi
        y=Box(hyper(Box(a,a)).lo,hyper(Box(b,b)).hi)
    else:
        y=hyper(x.value)
    return compose(x,y,1-y*y)

def variables(radius):
    t=box(Fraction(1,8))+Box(-radius,radius)
    return Jet(t,box(1),box(0)),Jet(t,box(0),box(1))

def features(radius,f,uv=None):
    u,v=variables(radius) if uv is None else uv
    phases=np.random.default_rng(100).uniform(0,2*np.pi,4)
    sine,cosine=[],[]
    for (a,b),p in zip(ice.WAVES,phases,strict=True):
        x=(u*float(a)+v*float(b))*(2*np.pi)+float(p)
        s,c=trig(x.value)
        sine.append(compose(x,s,c))
        cosine.append(compose(x,c,-s))
    return sine,cosine,jet(f)*2+-1

def raw(radius,f,mode,uv=None,model=None):
    s,c,t=features(radius,f,uv)
    if mode=='reference':
        weights=[.44,-.32,.18,.26]
        ridge=tanh(sum(c[i]*w for i,w in enumerate(weights))*3.2+t*.9,uv is not None)
        amplitude=(ridge*ridge*(-1)+1)*.73+.65
        return [sum(s[i]*w*float(ice.DIRECTIONS[i,j]) for i,w in enumerate(weights))
                *amplitude for j in range(2)]
    assert mode=='neural'
    z=s+c+[t]
    if model is None:
        model=ice.load_model()
    for layer in '123':
        w,b=model['w'+layer],model['b'+layer]
        assert w.shape==(len(z),len(b))
        z=[sum(x*float(y) for x,y in zip(z,col,strict=True))+float(bias)
           for col,bias in zip(w.T,b,strict=True)]
        if layer!='3':
            z=[tanh(x,uv is not None) for x in z]
    return z[:2]

def curl(x,y):
    return y.u-x.v

def evaluate(radius,f,mode):
    x,y=raw(radius,f,mode)
    bounds=(x.value,y.value)
    if any(2*t.lo<=-3*S or 2*t.hi>=3*S for t in bounds):
        return (*bounds,None)
    scale=box(-.14)*f
    return (*bounds,curl(x*scale,y*scale))

def report(t):
    if t is None:
        return 'unresolved'
    def decimal(k):
        return ('-' if k<0 else '')+str(abs(k)//10**12)+'.'+str(abs(k)%10**12).zfill(12)
    return '['+decimal(t.lo*10**12//S)+','+decimal(-((-t.hi*10**12)//S))+']'

def main():
    assert __debug__ and sha256((HERE/'NormalFieldProofPlan.md').read_bytes()).hexdigest()==PLAN
    print('field domain raw_x raw_y curl sign')
    for mode in ('reference','neural'):
        for label,r in [('centre',0),('square',S>>24)]:
            a,b,c=evaluate(r,.7,mode)
            sign='unresolved'
            if c is not None:
                if c.lo>0:
                    sign='positive'
                if c.hi<0:
                    sign='negative'
            print(mode,label,report(a),report(b),report(c),sign)

if __name__=='__main__':
    main()
