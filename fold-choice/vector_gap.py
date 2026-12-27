"""Registered contrast errors at the two schedules and their midpoint."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import islice
from pathlib import Path
from unittest.mock import patch
import numpy as np
import feature_draw as fd

S=fd.base.S
NAMES=('rough','normal')
FIELDS=('error','midpoint','half','excess','remainder')


def close(a,b,tol=1e-11):
    assert np.isfinite(a).all() and np.isfinite(b).all()
    np.testing.assert_allclose(a,b,atol=tol,rtol=0)


def split(x,y):
    def length(v):
        return np.linalg.norm(v,axis=-1)
    assert x.shape==y.shape and x.shape[-1] in (1,3)
    e=(length(x)+length(y))/2
    m=length(x+y)/2
    h=length(x-y)/2
    # Extended precision reduces cancellation for nearly coincident vectors.
    a,b=x.astype(np.longdouble),y.astype(np.longdouble)
    dot=lambda u,v:(u*v).sum(-1)
    s=dot(a,a)+dot(b,b)
    p=2*dot(a,b)
    close(m,np.sqrt(np.maximum(s+p,0))/2)
    close(h,np.sqrt(np.maximum(s-p,0))/2)
    excess=np.maximum(h-m,0)
    remainder=e-np.maximum(m,h)
    assert np.min(remainder)>=-1e-11
    if x.shape[-1]==1:
        close(remainder,0)
    close(m+excess+remainder,e)
    assert np.all(e<=np.hypot(m,h)+1e-11)
    return np.stack([e,m,h,excess,remainder],axis=-1)


def test():
    a=np.array([1.,0.,0.])
    b=np.array([0.,1.,0.])
    v=np.sqrt(.5)
    close(split(a,a*0),[.5,.5,.5,0,0])
    close(split(a*0,a*0),np.zeros(5))
    close(split(a,-3*a),[2,1,2,1,0])
    close(split(a,b),[1,v,v,0,1-v])
    close(split(2*b,2*a),2*split(a,b))
    close(split(a[:1],-a[:1]),[1,0,1,1,0])


def measure(q,gate,truth):
    material=S.material(S.packed(q)[...,2]/255.,np.tile(gate,(1,2)),'neural')
    assert material.shape==(164,4,16,4)
    close(np.linalg.norm(material[...,:3],axis=-1),1)
    out=[]
    for cols in (slice(3,4),slice(0,3)):
        p=material[...,cols]
        t=truth[...,cols]
        ref=t[:,0]-t[:,1]
        x=p[:,0]-p[:,1]-ref
        y=p[:,2]-p[:,3]-ref
        terms=split(x,y)
        errors=p.reshape(164,2,2,16,-1)-t[:,None]
        alt=errors[:,:,0]-errors[:,:,1]
        close(terms[...,0],np.sqrt((alt**2).sum(-1)).mean(1))
        out.append(terms.mean((0,1)))
    return np.stack(out)


def evaluate():
    with redirect_stdout(StringIO()):
        x,fold,ref,_,controls=fd.study.inputs()
    packed=S.packed(ref)
    gate=S.smooth((packed[...,0]/255.-.04)/.90)
    truth=fd.study.material(packed[...,2],gate,'reference')
    archive=Path(__file__).with_name('feature-draw.txt').read_text().splitlines()
    old=(fd.base.P/'weather.txt').read_text().splitlines()
    expected={r[1]:np.array([r[8],r[10]],float) for r in map(str.split,old)
              if r[:1]==['errors'] and r[2]=='average'}
    coarse=measure(controls['coarse'],gate,truth)
    close(coarse[:,0],expected['coarse'],1e-10)
    grid=np.full((64,2,2,5),np.nan)
    for k,labels,_ in islice(fd.score.assignments(),4):
        if k==0:
            np.testing.assert_array_equal(labels,fold)
            control=np.stack([measure(state,gate,truth) for state in fd.score.fit(x,ref,labels)])
            close(control[:,:,0],[expected['main'],expected['both']],1e-10)
        for seed in range(18024,18040):
            i=(seed-18024)*4+k
            with patch.object(fd.study,'features',lambda x,t:fd.features(x,t,seed)):
                q=fd.score.fit(x,ref,labels)
            row=archive[i+1].split()
            assert row[:2]==[str(seed),str(k)]
            close(fd.base.score(fd.base.energies(q,ref))[:,2],np.array(row[2:7],float),1e-12)
            grid[i]=np.stack([measure(state,gate,truth) for state in q])
    assert np.isfinite(grid).all()
    return coarse,control,grid


def report(coarse,control,grid):
    print('seed partition arm channel',*FIELDS)
    def record(seed,k,arm,scores):
        for name,row in zip(NAMES,scores,strict=True):
            print(seed,k,arm,name,*(f'{v:.14f}' for v in row))
    record('-', '-', 'coarse',coarse)
    for i,pair in enumerate([control,*grid],-1):
        for arm,z in zip(fd.base.ARMS,pair,strict=True):
            record(18024+i//4,0 if i<0 else i%4,arm,z)
    print('channel comparison lower tied higher')
    def counts(label,d):
        signs=[fd.base.sign(v) for v in d]
        print(name,label,*(signs.count(v) for v in 'LTH'))
    for j,name in enumerate(NAMES):
        for a,arm in enumerate(fd.base.ARMS):
            for k in (0,1):
                counts(arm+'_'+FIELDS[k]+'_vs_coarse',grid[:,a,j,k]-coarse[j,0])
        d=grid[:,1,j]-grid[:,0,j]
        for key,col in zip(FIELDS,d.T,strict=True):
            counts(key,col)
        print(name,'opposite',sum({fd.base.sign(v),fd.base.sign(w)}=={'L','H'} for v,w in d[:,:2]))
    for i,arm in enumerate(fd.base.ARMS):
        print(arm,'below_both',int(np.all(grid[:,i,:,0]<coarse[:,0]-1e-9,axis=1).sum()))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
    report(*evaluate())
