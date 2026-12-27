"""Rational two-step replay conditional on the stored starting point and rates."""
from fractions import Fraction as F
from math import floor
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from coarse_blend import inputs,fd
from transition.cell import rates


def pair(z,rates_,a,b):
    h,r=z
    delta,loss,deposit,rate=rates_
    def run(first,last):
        heat,rime=h,r
        negative=True
        for dt in (first,last):
            energy=heat+delta*dt
            heat=energy/(1+loss*dt) if energy>0 else energy
            negative=negative and heat<0
            rime=rime+(deposit-rime)*min(1,rate*dt) if heat<0 else F(0)
        depth=max(F(0),-heat)
        t=min(1,depth*F(5,8))
        raw=F(17,20)*rime*t*t*(3-2*t)
        return (heat,rime,depth,raw),negative
    x,c=run(a,b)
    y,d=run(b,a)
    if c and d:
        decay=max(0,1-rate*a)*max(0,1-rate*b)
        assert x==y and x[:2]==(h+delta*(a+b),deposit+(r-deposit)*decay)
    return x,y,c and d


def tests():
    a,b=F(1,4),F(3,4)
    rates_=(F(-1),F(1),F(1),F(2))
    x,y,c=pair((F(-1),F(0)),rates_,a,b)
    assert c and x==y and x[:2]==(-2,1)
    x,y,c=pair((F(1,2),F(0)),rates_,a,b)
    assert not c and x[2]!=y[2]
    x,y,c=pair((F(0),F(1)),(F(0),*rates_[1:]),a,b)
    assert not c and x==y==(0,0,0,0)


def main():
    tests()
    obs=fd.study.obs
    initial,events=obs.pond.generate('train')
    selected=np.isin(events[:,3,2],np.array(obs.PRIMARY)*60)
    events=events[selected]
    z=obs.pond.rollout(initial[selected],events[:,:3],obs.solver(10))[:,-1]
    e=events[:,3]
    values=np.stack(rates(e),axis=1)
    _,raw,code,gate,_,_=inputs()
    with redirect_stdout(StringIO()):
        states=fd.study.inputs()[-1]['coarse']
    data={}
    assert len(z)==328
    for i in range(len(z)):
        row,j=divmod(i,2)
        assert e[i,2]==int(e[i,2])
        a,b=F(480,3600),F(int(e[i,2])-480,3600)
        x,y,c=pair(tuple(map(F,z[i])),tuple(map(F,values[i])),a,b)
        for q,k in [(x,j),(y,j+2)]:
            assert max(abs(float(v)-r) for v,r in zip(q[:2],states[row,k],strict=True))<1e-11
            assert abs(float(q[3])-raw[row,k])<1e-11
            assert floor(255*q[3]+F(1,2))==code[row,k]
        stored=raw[row,j]!=raw[row,j+2]
        exact=x[3]!=y[3]
        data.setdefault((j,int(gate[row,j]>0)),[]).append(
            (c,x[2]!=y[2],exact,stored,stored and not exact,exact and not stored,abs(x[3]-y[3])))
    print('order open rows frozen unequal_depth unequal_frost stored vanished hidden max_exact_frost_gap')
    for (j,active),items in sorted(data.items()):
        *counts,gap=zip(*items)
        print(['wet','dry'][j],active,len(items),*map(sum,counts),f'{float(max(gap)):.17g}')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
