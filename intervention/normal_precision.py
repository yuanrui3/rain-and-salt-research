"""Fixed near-threshold checks against exact dyadic stored components."""
from fractions import Fraction as F
from functools import lru_cache
from math import factorial,nextafter,inf
from itertools import product
import json,struct
from clear_material import Clear,deviation,digest
from pair import unit

BOUND=F(1,64)
GUARD=F(1,10**12)


def pi_bounds():
    def arc(q,n):
        return sum(F((-1)**j,(2*j+1)*q**(2*j+1)) for j in range(n))
    a=16*arc(5,34)-4*arc(239,13)
    b=16*arc(5,35)-4*arc(239,12)
    scale=10**40
    assert int(a*scale)==int(b*scale)
    return F(int(a*scale),scale),F(int(b*scale)+1,scale)


PI=pi_bounds()


@lru_cache(None)
def trig(angle,sine):
    lo,hi=[p*angle/180 for p in PI]
    assert 0<lo<hi<1
    def poly(x,n):
        return sum((-1)**j*x**(2*j+sine)/factorial(2*j+sine) for j in range(n))
    return poly(lo if sine else hi,6),poly(hi if sine else lo,7)


def rotation(a,b,t):
    cs=trig(t,0)
    sn=trig(t,1)
    out=[]
    for u,v in zip(a,b):
        choices={float(u*c+v*s) for c,s in product(cs,sn)}
        assert len(choices)==1
        out.append(choices.pop())
    return tuple(out)


def above(a,b,t=BOUND):
    a,b=tuple(map(F,a)),tuple(map(F,b))
    dot=lambda x,y:sum(u*v for u,v in zip(x,y))
    assert dot(a,b)>0
    c2=dot(a,b)**2/(dot(a,a)*dot(b,b))
    lo,hi=trig(t,0)
    assert c2<lo**2 or c2>hi**2
    return c2<lo**2


def records():
    bases=[((0,0,1),(1,0,0),1),((3,0,4),(4,0,-3),5),((1,2,2),(2,-2,1),3)]
    for idx,(p,q,d) in enumerate(bases):
        a,b=[tuple(F(x,d) for x in v) for v in (p,q)]
        assert sum(x*y for x,y in zip(a,b))==0
        assert sum(x*x for x in a)==sum(y*y for y in b)==1
        r=tuple(map(float,a))
        center=rotation(a,b,BOUND)
        yield idx,'center',r,center
        for sign in (-1,1):
            for n in (5,7,9,11,13):
                v=rotation(a,b,BOUND+sign*F(1,10**n))
                assert above(r,v)==(sign>0)
                yield idx,f'{sign:+}e-{n}',r,v
            x,y,z=center
            for j in range(1,17):
                x=nextafter(x,sign*inf)
                yield idx,f'ulp{sign*j:+}',r,(x,y,z)


def encode(a,fmt):
    if fmt=='json':
        return tuple(json.loads(json.dumps(a)))
    if fmt=='digits9':
        return tuple(float(format(x,'.9g')) for x in a)
    return tuple(struct.unpack('>'+fmt,struct.pack('>'+fmt,x))[0] for x in a)


def inspect():
    for i,case,a,b in records():
        original=above(a,b)
        for fmt in ('json','digits9','f','e'):
            u,v=encode(a,fmt),encode(b,fmt)
            exact=above(u,v)
            near=above(u,v,BOUND-GUARD) and not above(u,v,BOUND+GUARD)
            try:
                unit(list(u))
                unit(list(v))
            except ValueError:
                angle=None
            else:
                ref=Clear('point',0,'record',u,.5)
                data=dict(origin=digest(['record','raw']),normal=list(v),rough=.5)
                angle=deviation(data,ref,'raw')[0]
            yield i,case,fmt,original,exact,near,angle


if __name__=='__main__':
    rows=list(inspect())
    assert len(rows)==516
    for fmt in ('json','digits9','f','e'):
        batch=[r for r in rows if r[2]==fmt]
        accepted=[r for r in batch if r[-1] is not None]
        wrong=[r for r in accepted if (r[-1]>BOUND)!=r[4]]
        print(fmt,'total',len(batch),'rejected',len(batch)-len(accepted),
              'changed',sum(r[3]!=r[4] for r in batch),
              'changed_accepted',sum(r[3]!=r[4] for r in accepted),
              'ties',sum(r[-1]==BOUND for r in accepted),
              'mismatch',len(wrong),'outside',sum(not r[5] for r in wrong))
        for row in wrong:
            print('mismatch',*row)
