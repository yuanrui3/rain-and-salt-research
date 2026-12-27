"""Diffuse action response on matched arrays, without loading any replay inputs."""
import numpy as np

LABELS = ('Z',)+tuple(f'{a}{k}' for a in (45,75) for k in ('+X','+Y','-X','-Y'))
EPS = 1e-12


def directions():
    out = [(0.,0.,1.)]
    for a in np.deg2rad([45.,75.]):
        h,z = np.sin(a),np.cos(a)
        out.extend([(h,0.,z),(0.,h,z),(-h,0.,z),(0.,-h,z)])
    return np.array(out)


def radicals():
    x = np.sqrt(2.)
    y = np.sqrt(6.)
    out = [[0.,0.,1.]]
    for h,z in [(1/x,1/x),((y+x)/4,(y-x)/4)]:
        for axis in range(4):
            v = [0.,0.,z]
            v[axis%2] = h if axis<2 else -h
            out.append(v)
    return np.array(out)


def close(a,b):
    np.testing.assert_allclose(a,b,rtol=0,atol=EPS,equal_nan=False)


def evaluate(pred,ref,second=False):
    """Inputs in night, site, order, action, xyz order. Average nights and sites."""
    if pred.shape!=ref.shape or pred.ndim!=5 or pred.shape[2:]!=(2,2,3) or not pred.size:
        raise ValueError('need matched night/site/order/action/xyz')
    for n in (pred,ref):
        if not np.isfinite(n).all() or np.any(n[...,2]<0):
            raise ValueError('invalid hemisphere')
        close(np.linalg.norm(n,axis=-1),1.)
    lamps = radicals() if second else directions()
    u,v = (np.einsum('...i,li->...l',n,lamps) if second else n@lamps.T for n in (pred,ref))
    def score(p,t):
        if second:
            e = p-t
            d = e[...,1,:]-e[...,0,:]
        else:
            d = (p[...,1,:]-p[...,0,:])-(t[...,1,:]-t[...,0,:])
        return np.mean(d*d,axis=(0,1))
    signed = score(u,v)
    clipped = score((u+abs(u))/2,(v+abs(v))/2) if second else score(u.clip(min=0),v.clip(min=0))
    e = (pred-ref).reshape(-1,2,2,3)
    d = e[:,:,1]-e[:,:,0]
    gram = np.einsum('noi,noj->oij',d,d)/len(d)
    normal = np.trace(gram,axis1=1,axis2=2)
    close(signed,np.einsum('li,oij,lj->ol',lamps,gram,lamps))
    close(signed[:,1:5].sum(axis=1),normal+signed[:,0])
    close(clipped[:,0],signed[:,0])
    def counts(x):
        return np.sum(x,axis=(0,1,2,3))
    return clipped,signed,normal,counts(u<0),counts(v<0),counts(abs(u)<=EPS),counts(abs(v)<=EPS)


def compare(first,second):
    assert len(first)==len(second)==7
    for j,(a,b) in enumerate(zip(first,second)):
        if j<3:
            close(a,b)
        else:
            np.testing.assert_array_equal(a,b)
