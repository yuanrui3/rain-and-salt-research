"""Pointwise distance to an unnormalized chord and to its normalized image."""
import numpy as np
from blend import local


def dot(a,b):
    return np.sum(a*b,axis=-1)


def length(x):
    return np.sqrt(dot(x,x))


def divide(a,b):
    return np.divide(a,b,out=np.zeros_like(a),where=b!=0)


def project(u,v,t):
    assert u.shape==v.shape==t.shape and u.shape[-1]==3
    for p in (u,v,t):
        np.testing.assert_allclose(length(p),1.,rtol=0,atol=1e-11)
    mid=(u+v)/2
    c=length(mid)
    if np.any(c<1e-12):
        raise ValueError('ambiguous antipodal pair')
    d=v-u
    f=np.clip(divide(dot(t-u,d),dot(d,d)),0,1)
    chord=length(u+f[...,None]*d-t)
    # Project onto the orthonormal bisector and tangent, then clamp the angle.
    m=mid/c[...,None]
    tangent=d-dot(d,m)[...,None]*m
    w=divide(tangent,length(tangent)[...,None])
    half=np.arctan2(length(d)/2,c)
    angle=np.clip(np.arctan2(dot(t,w),dot(t,m)),-half,half)
    q=np.cos(angle)[...,None]*m+np.sin(angle)[...,None]*w
    arc=length(q-t)
    # Stationary point of the normalized chord objective in its original parameter.
    a=dot(t,d)*dot(u,u)-dot(t,u)*dot(u,d)
    b=dot(t,d)*dot(u,d)-dot(t,u)*dot(d,d)
    r=u+np.clip(divide(-a,b),0,1)[...,None]*d
    other=np.minimum(np.minimum(length(t-u),length(t-v)),length(t-r/length(r)[...,None]))
    np.testing.assert_allclose(other,arc,rtol=0,atol=1e-10)
    assert np.all(abs(chord-arc)<=1-c+1e-11)
    return chord,arc


def scalar(u,v,t):
    ans=abs(np.clip(t,np.minimum(u,v),np.maximum(u,v))-t)
    other=np.where((u-t)*(v-t)<=0,0.,np.minimum(abs(u-t),abs(v-t)))
    np.testing.assert_allclose(ans,other,rtol=0,atol=1e-12)
    return ans


def tests():
    x,y,z=np.eye(3)
    mid=(x+y)/np.sqrt(2)
    tiny=np.array([np.cos(1e-8),np.sin(1e-8),0.])
    for u,v,t,dist in [(x,x,x,0.),(x,x,y,np.sqrt(2)),(x,y,z,np.sqrt(2)),
                        (x,y,mid,0.),(x,y,-x,np.sqrt(2)),(x,y,x,0.),
                        (x,tiny,tiny,0.),(x,y,(mid+z)/np.sqrt(2),np.sqrt(2-np.sqrt(2)))]:
        for a,b in [(u,v),(v,u)]:
            chord,arc=project(a,b,t)
            np.testing.assert_allclose(arc,dist,rtol=0,atol=1e-10)
            np.testing.assert_allclose(chord,local((a-t)[None],(b-t)[None]),rtol=0,atol=1e-11)
    try:
        project(x,-x,x)
    except ValueError:
        pass
    else:
        raise AssertionError('antipodal pair accepted')
    np.testing.assert_array_equal(scalar(np.array([0.,2.]),np.array([1.,1.]),.5),[0.,.5])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    tests()
