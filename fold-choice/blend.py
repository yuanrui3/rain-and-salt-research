"""Certified numerical bounds for blending the two predicted contrasts."""
import numpy as np


def dot(a,b):
    return np.einsum('ij,ij->i',a,b)


def length(a):
    return np.sqrt(dot(a,a))


def local(x,y):
    d=y-x
    size=dot(d,d)
    a=np.clip(np.divide(-dot(x,d),size,out=np.zeros_like(size),where=size>0),0,1)
    optimum=length(x+a[:,None]*d)
    if x.shape[1]==1:
        other=np.where(dot(x,y)<=0,0,np.minimum(abs(x[:,0]),abs(y[:,0])))
    else:
        assert x.shape[1]==3
        height=length(np.cross(x,d))/np.where(size>0,length(d),1.)
        other=np.where(dot(x,d)>=0,length(x),np.where(dot(y,d)<=0,length(y),height))
    np.testing.assert_allclose(optimum,other,atol=1e-11,rtol=0)
    return optimum.mean()


def common(x,y):
    d=y-x
    def at(a):
        point=(1-a)*x+a*y
        n=length(point)
        u=point/np.where(n>0,n,1.)[:,None]
        return n.mean(),dot(u,d).mean(),u
    lo,hi=0.,1.
    for _ in range(42):
        mid=(lo+hi)/2
        if at(mid)[1]<0:
            lo=mid
        else:
            hi=mid
    e,g,u=at(lo)
    f,h,v=at(hi)
    # At a kink the adjacent supporting vectors can have opposite slopes.
    z=u if g>=0 else v if h<=0 else (h*u-g*v)/(h-g)
    z=z/np.maximum(1.,length(z))[:,None]
    assert length(z).max()<=1+1e-14
    lower=min(dot(z,x).mean(),dot(z,y).mean())
    upper,a=min((e,lo),(f,hi))
    assert -1e-14<=upper-lower<=1e-11,(upper,lower)
    return upper,lower,a


def solve(x,y):
    assert x.shape==y.shape and np.isfinite(x).all() and np.isfinite(y).all()
    a,b=length(x).mean(),length(y).mean()
    error=(a+b)/2
    mid=length((x+y)/2).mean()
    best=local(x,y)
    shared,lower,t=common(x,y)
    assert best<=shared+1e-11 and shared<=min(a,b,mid)+1e-11 and mid<=error+1e-11
    return error,mid,shared,lower,best,t


def tests():
    for x,y,expected in [([[2.]], [[-1.]],0.),([[2.]],[[4.]],2.),
                          ([[3.]],[[3.]],3.),([[0.]],[[0.]],0.),
                          ([[1.,2.,0.]],[[1.,-2.,0.]],1.),
                          ([[1.,2.,3.]],[[1.,2.,3.]],np.sqrt(14))]:
        for a,b in [(x,y),(y,x)]:
            result=solve(np.array(a),np.array(b))
            np.testing.assert_allclose(result[2:5],expected,rtol=0,atol=1e-11)
    out=solve(np.array([[1.],[0.]]),np.array([[0.],[1.]]))
    np.testing.assert_allclose(out[2:5],[.5,.5,0],rtol=0,atol=1e-11)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    tests()
