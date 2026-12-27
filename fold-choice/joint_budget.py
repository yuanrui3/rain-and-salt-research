"""Can the same local choices improve endpoints and signed contrasts?"""
from contextlib import redirect_stdout
from io import StringIO
from itertools import islice,product
from pathlib import Path
from unittest.mock import patch
import numpy as np
from endpoint_arc import dot,length,divide
from vector_gap import S,fd,close
from two_budget import allocate

ROOT=Path(__file__).parent
TIE=1e-9
GUARD=1e-11


def archive():
    limits={}
    for row in (ROOT/'blend-endpoint.txt').read_text().splitlines()[2:4]:
        _,name,a,b,_,c,*_=row.split()
        limits[name]=np.array([a,b,c],float)-TIE
    minima={}
    for row in (ROOT/'endpoint-floor.txt').read_text().splitlines()[4:394]:
        s,k,arm,name,a,b,_=row.split()
        if name!='chord':
            key=int(s),int(k),arm
            minima.setdefault(key,{})['normal' if name=='arc' else name]=np.array([a,b],float)
    keys=set(product(range(18024,18040),range(4),fd.base.ARMS))
    assert set(minima)==keys|{(18023,0,arm) for arm in fd.base.ARMS}
    def passes(key):
        diff=np.stack([limits[n][:2]-minima[key][n] for n in limits])
        assert abs(diff).min()>GUARD
        return diff.min()>0
    survivors=sorted(key for key in minima if passes(key))
    assert len(survivors)==5 and all(s>18023 for s,k,arm in survivors)
    return limits,minima,survivors


def score(e):
    return np.array([length(e[0]).mean(),length(e[1]).mean(),length(e[0]-e[1]).mean()])


def rough(u,v,t,limit,prior,weights=False):
    x,y=u-t,v-t
    lo,hi=np.minimum(x,y),np.maximum(x,y)
    start=np.clip(0.,lo,hi)
    base=score(start[...,None])
    close(base[:2],prior)
    gain=abs(start[1]-start[0])
    direction=np.sign(start[::-1]-start)
    cap=np.where(direction>0,hi-start,np.where(direction<0,start-lo,0.))
    n=len(gain)
    budget=limit[:2]-base[:2]
    assert budget.min()>GUARD
    _,cut=allocate(cap,n*budget,gain)
    movement,primal=allocate(cap,n*(budget-GUARD),gain)
    end=start+movement*direction
    close(abs(end)-abs(start),movement)
    w=np.clip(divide(end-x,y-x),0,1)
    actual=u+w*(v-u)-t
    close(actual,end)
    values=score(actual[...,None])
    close(values[2],base[2]-primal/n)
    assert np.all(values[:2]<limit[:2])
    lower=base[2]-cut/n
    assert lower<=values[2]+1e-13
    status='excluded' if lower>limit[2]+GUARD else 'pass' if values[2]<limit[2]-GUARD else 'open'
    if weights:
        return w,values
    return base[2],lower,values,status


def normals(u,v,t,limit,prior,weights=False):
    d=v-u
    a=dot(t,d)*dot(u,u)-dot(t,u)*dot(u,d)
    b=dot(t,d)*dot(u,d)-dot(t,u)*dot(d,d)
    w=np.clip(divide(-a,b),0,1)
    def normalize(q):
        assert length(q).min()>0
        return q/length(q)[...,None]
    q=normalize(u+w[...,None]*d)
    w=np.where(length(u-t)<length(q-t),0.,w)
    q=normalize(u+w[...,None]*d)
    w=np.where(length(v-t)<length(q-t),1.,w)
    q=normalize((1-w[...,None])*u+w[...,None]*v)
    close(length(q),1.)
    scores=score(q-t)
    close(scores[:2],prior)
    if weights:
        return w
    return scores,'pass' if np.all(scores<limit-GUARD) else 'open'


def cases(keys):
    with redirect_stdout(StringIO()):
        x,_,ref,_,_=fd.study.inputs()
    packed=S.packed(ref)
    gate=S.smooth((packed[...,0]/255.-.04)/.90)
    def pack(m):
        return m.transpose(1,0,2,3).reshape(2,164*16,4)
    truth=pack(fd.study.material(packed[...,2],gate,'reference'))
    for s,k,arm in keys:
        _,labels,_=next(islice(fd.score.assignments(),k,None))
        with patch.object(fd.study,'features',lambda x,tr:fd.features(x,tr,s)):
            q=fd.score.fit(x,ref,labels)[list(fd.base.ARMS).index(arm)]
        p=fd.study.material(S.packed(q)[...,2],np.tile(gate,(1,2)),'neural')
        yield (s,k,arm),pack(p[:,:2]),pack(p[:,2:]),truth


def main():
    limits,minima,keys=archive()
    print('screen grid 128 pass 5 original 2 pass 0')
    print('seed partition arm rough_start rough_bound rough_wet rough_dry rough_contrast '
          'normal_wet normal_dry normal_contrast rough_status normal_status')
    for key,u,v,t in cases(keys):
        a,b,r,status=rough(u[...,3],v[...,3],t[...,3],limits['rough'],minima[key]['rough'])
        z,other=normals(u[...,:3],v[...,:3],t[...,:3],limits['normal'],minima[key]['normal'])
        print(*key,*(f'{x:.15f}' for x in [a,b,*r,*z]),status,other)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
