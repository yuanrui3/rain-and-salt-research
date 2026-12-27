"""Distance to a pair of independent three-dimensional chords."""
import numpy as np
from endpoint_arc import dot,divide,length


def closest(p,d,e,start):
    def clip(a):
        return np.clip(a,0,1)
    candidates=[start]
    for i in [0.,1.]:
        a=np.full(len(p),i)
        b=clip(divide(-dot(p+i*d,e),dot(e,e)))
        candidates.append(np.stack([a,b]))
    for i in [0.,1.]:
        b=np.full(len(p),i)
        a=clip(divide(-dot(p+i*e,d),dot(d,d)))
        candidates.append(np.stack([a,b]))
    # Cross products avoid subtracting nearly equal squared lengths.
    n=np.cross(d,e)
    denom=dot(n,n)
    a=clip(divide(dot(np.cross(e,p),n),denom))
    b=clip(divide(dot(np.cross(p,d),n),denom))
    candidates.append(np.stack([a,b]))
    weights=np.stack(candidates)
    assert weights.min()>=0 and weights.max()<=1
    residual=p+weights[:,0,:,None]*d+weights[:,1,:,None]*e
    idx=np.argmin(length(residual),axis=0)
    col=np.arange(len(p))
    q=residual[idx,col]
    upper=length(q)
    unit=q/np.where(upper>1e-11,upper,1.)[:,None]
    lower=np.maximum(0.,np.min([dot(unit,z) for z in [p,p+d,p+e,p+d+e]],axis=0))
    assert length(unit).max()<=1+1e-14
    np.testing.assert_allclose(lower,upper,rtol=0,atol=1e-10)
    return weights[idx,:,col].T,lower


def tests():
    x,y,z=np.eye(3)
    zero=0*x
    cases=[(-.2*x-.3*y+z,x,y,1.),(2*x+y,x,y,np.sqrt(5)),
           (-.3*x+z,x,2*x,1.),(-.5*x,x,zero,0.),
           (z,zero,zero,1.),(-.5*x-.25e-8*y,x,x+1e-8*y,0.),
           (-.5*x-2*y,x,y,1.),(x+y,-x,-y,0.)]
    p,d,e,expected=map(np.array,zip(*cases))
    w,value=closest(p,d,e,np.zeros((2,len(p))))
    np.testing.assert_allclose(value,expected,rtol=0,atol=1e-10)
    np.testing.assert_allclose(length(p+w[0,:,None]*d+w[1,:,None]*e),expected,atol=1e-10,rtol=0)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    tests()
