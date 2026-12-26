"""Independent Cartesian check of weighted predictions on registered sites."""
import numpy as np


def normalize(v):
    length = np.linalg.norm(v,axis=-1,keepdims=True)
    if np.any(length==0):
        raise ArithmeticError('Degenerate Cartesian direction')
    return v/length


def normal_pair(a,b,q,cap):
    u,v = normalize(a),normalize(b)
    if np.any(np.linalg.norm(u+v,axis=-1)<1e-8):
        raise ArithmeticError('Ill-conditioned near-antipodes in the registered data')
    t = np.asarray(q)[:,None,None]
    mean = normalize(t*u+(1-t)*v)
    da = np.linalg.norm(mean-u,axis=-1)
    db = np.linalg.norm(mean-v,axis=-1)
    if np.any((da>cap+1e-12)&(db>cap+1e-12)):
        raise ArithmeticError('No overlap')
    # If one cap is violated, rotate by the full allowance from that target.
    # Cross products avoid subtracting almost identical projected vectors.
    center = mean.copy()
    for start,end,distance in ((u,v,da),(v,u,db)):
        mask = distance>cap+1e-15
        if np.any(mask):
            x,y = start[mask],end[mask]
            direction = normalize(np.cross(np.cross(x,y),x))
            center[mask] = (1-cap*cap/2)*x + cap*np.sqrt(1-cap*cap/4)*direction
    if not np.isfinite(center).all():
        raise ArithmeticError('Nonfinite center')
    np.testing.assert_allclose(np.linalg.norm(center,axis=-1),1,rtol=0,atol=1e-12)
    return np.linalg.norm(center-u,axis=-1),np.linalg.norm(center-v,axis=-1)


def scalar_pair(a,b,q,cap):
    t = np.asarray(q)[:,None]
    w = a+(1-t)*(b-a)
    out = np.clip(w,np.maximum(a,b)-cap,np.minimum(a,b)+cap)
    return np.abs(out-a),np.abs(out-b)


def compare(a,b,true,codes,cap,normal,results):
    predictions = {'Midpoint':np.full(len(true),.5),**codes,'Oracle':true,'Free':true}
    assert results.keys()==predictions.keys()
    for name,p in predictions.items():
        bound = cap if name!='Free' else (2 if normal else 1)
        check = normal_pair if normal else scalar_pair
        x,y = check(a,b,p,bound)
        assert max(x.max(),y.max())<=bound+1e-12
        l,dx,dy = results[name]
        np.testing.assert_allclose(dx,x,atol=1e-12,rtol=0)
        np.testing.assert_allclose(dy,y,atol=1e-12,rtol=0)
        np.testing.assert_allclose(l,y*y+np.asarray(true)[:,None]*(x*x-y*y),atol=1e-12,rtol=0)
