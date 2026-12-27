"""Independent grid, Lipschitz envelope and direct support-product check."""
from pathlib import Path
import math
import numpy as np
from storm_support_score import inputs,fields,response


def norm(x):
    return np.sqrt(np.sum(x*x,axis=-1))


def check(a,b):
    np.testing.assert_allclose(a,b,rtol=0,atol=1e-12)


def main():
    data=(Path(__file__).with_name('storm-support.txt')).read_text().splitlines()
    assert data[0].startswith('excluded ')
    record={r[0]:np.array(r[1:],float) for r in map(str.split,data[1:])}
    u,v,t,goals,sag=inputs()
    w=record['coefficients']
    assert len(w)==164 and min(w)>=0 and max(w)<=1
    p=(1-w[None,:,None,None])*u+w[None,:,None,None]*v
    normals=p[...,:3]
    normals/=norm(normals)[...,None]
    errors=[]
    for col in (slice(3,4),slice(0,3)):
        a,b=p[...,col]
        c,d=t[...,col]
        errors.extend(norm(z).mean() for z in (a-c,b-d,a-b-(c-d)))
    check(errors,record['scores'])
    check(max(errors-goals),record['bounds'][1])
    q=record['support']
    check(q.sum(),1)
    assert np.all(q>=0) and np.all(q[2:5]==0)
    x,y=fields(u,t),fields(v,t)
    _,_,_,units=response(x,y,q)
    assert norm(units).max()<=1+1e-13
    def support(i,arr):
        return math.fsum(q[j]*sum(float(a)*float(b) for a,b in zip(units[j,i,k],arr[j,i,k]))
                         for j in (0,1,5) for k in range(16))/16
    bound=math.fsum(min(support(i,x),support(i,y)) for i in range(164))/164-q @ (goals+sag)
    check(bound,record['bounds'][0])
    print('direct',f'{bound:.15f}')
    early=u[...,:3]
    late=v[...,:3]
    check(norm(early),1.)
    check(norm(late),1.)
    shifts=1-np.sqrt(np.maximum(0.,(1+np.sum(early*late,axis=-1))/2))
    check(shifts,1-norm((early+late)/2))
    allowance=np.maximum(shifts,0).sum(0).mean()
    check(allowance,sag[5])
    weights=np.array([q[[0,1,5]],[.122,.045,.833]])
    check(weights.sum(1),1.)
    z=np.linspace(0,1,4097)[:,None,None]
    costs=[]
    rates=[]
    for i in range(164):
        a=u[:,i,:,3]-t[:,i,:,3]
        b=v[:,i,:,3]-t[:,i,:,3]
        c=early[0,i]-early[1,i]-(t[0,i,:,:3]-t[1,i,:,:3])
        d=late[0,i]-late[1,i]-(t[0,i,:,:3]-t[1,i,:,:3])
        rough=abs((1-z)*a+z*b).mean(2)
        normal=norm((1-z)*c+z*d).mean(1)
        costs.append((np.column_stack([rough,normal]) @ weights.T).min(0))
        rates.append(weights @ np.r_[abs(b-a).mean(1),norm(d-c).mean()])
    minimum=np.mean(costs,axis=0)
    guard=np.mean(rates,axis=0)/8192
    correction=weights[:,2]*allowance
    thresholds=weights @ goals[[0,1,5]]
    lower=minimum-guard-correction-thresholds
    print('weights grid guard normalization threshold lower')
    for i,key in enumerate(['original','rounded']):
        print(key,*(f'{a[i]:.15f}' for a in (minimum,guard,correction,thresholds,lower)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
