"""Small finite games and certified lower supports for shared decisions."""
import numpy as np


def game(p):
    p=np.asarray(p,float)
    n,m=p.shape
    a=2+p/max(abs(p).max(),1e-15)
    tab=np.zeros((m+1,n+m+1))
    tab[:m,:n]=a.T
    tab[:m,n:n+m]=np.eye(m)
    tab[:m,-1]=1
    tab[m,:n]=-1
    basic=np.arange(n,n+m)
    for _ in range(10000):
        enter=np.flatnonzero(tab[m,:-1]<-1e-12)
        if len(enter)==0:
            break
        j=enter[0]
        pivots=np.flatnonzero(tab[:m,j]>1e-12)
        ratios=tab[pivots,-1]/tab[pivots,j]
        tied=pivots[ratios<=ratios.min()+1e-14]
        k=tied[np.argmin(basic[tied])]
        row=tab[k]/tab[k,j]
        tab-=tab[:,j,None]*row
        tab[k]=row
        basic[k]=j
    else:
        raise ArithmeticError('simplex limit')
    v=np.zeros(n+m)
    v[basic]=tab[:m,-1]
    mix=np.maximum(v[:n],0)
    q=np.maximum(tab[m,n:n+m],0)
    mix/=mix.sum()
    q/=q.sum()
    assert abs(max(mix @ p)-min(p @ q))<1e-11
    return mix,q


def response(x,y,w):
    # Layout is criterion, storm, site, component.
    assert x.shape==y.shape and x.ndim==4 and len(w)==len(x)
    assert min(w)>=0 and abs(sum(w)-1)<1e-13
    d=y-x
    def average(v):
        return w @ v.mean(2)
    def tangent(z):
        p=x+z[None,:,None,None]*d
        norm=np.linalg.norm(p,axis=-1)
        unit=p/np.where(norm>0,norm,1.)[...,None]
        return average((unit*d).sum(-1)),unit
    lo=np.zeros(x.shape[1])
    hi=np.ones_like(lo)
    for _ in range(42):
        z=(lo+hi)/2
        slope,_=tangent(z)
        lo,hi=np.where(slope<0,z,lo),np.where(slope<0,hi,z)
    a,u=tangent(lo)
    b,v=tangent(hi)
    frac=np.where(a>=0,0.,np.where(b<=0,1.,-a/np.where(b>a,b-a,1.)))
    units=u+(v-u)*frac[None,:,None,None]
    units/=np.maximum(1.,np.linalg.norm(units,axis=-1))[...,None]
    lower=np.minimum(average((x*units).sum(-1)),average((y*units).sum(-1)))
    z=(lo+hi)/2
    losses=np.linalg.norm(x+z[None,:,None,None]*d,axis=-1)
    upper=average(losses)
    assert np.all(upper>=lower-1e-13) and (upper-lower).max()<1e-11
    return z,losses.mean((1,2)),lower.mean(),units


def tests():
    for p in [np.eye(6),np.ones((8,6)),np.array([[1.,0.],[0.,1.],[.2,.2]])]:
        a,b=game(p)
        assert min(a)>=0 and min(b)>=0
        if len(p)==3:
            assert abs(a[-1]-1)<1e-12
    x=np.array([0.,1.]).reshape(2,1,1,1)
    y=1-x
    _,_,low,_=response(x,y,np.array([.5,.5]))
    assert abs(low-.5)<1e-11 and low>.4
    _,loss,low,_=response(x,x,np.array([.5,.5]))
    np.testing.assert_allclose(loss,[0.,1.])
    assert low==.5
    a=x[:1]-1
    z,_,low,_=response(a,-2*a,np.ones(1))
    assert abs(z[0]-1/3)<1e-11 and abs(low)<1e-11


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    tests()
