"""Hold predictions paired under different draws of the nonlinear features."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import islice
from unittest.mock import patch
import math
import numpy as np
import score
from feature_grid import check,shares

base=score.base
study=score.study
NAMES=(*base.NAMES,'contrast_error')


def features(x,train,seed):
    rows=x[train].reshape(-1,15)
    z=(x-rows.mean(0))/np.maximum(rows.std(0),1e-10)
    rng=np.random.default_rng(seed)
    w=rng.normal(0,1/np.sqrt(15),size=(15,96))
    b=rng.normal(0,.3,96)
    return np.concatenate([z,np.ones_like(z[...,:1]),np.tanh(z @ w+b)],axis=-1)


def error(q,ref):
    a=base.S.mm(q).reshape(len(q),2,2)
    b=base.S.mm(ref)
    e=np.mean(abs((a[:,:,0]-a[:,:,1])-(b[:,0]-b[:,1])[:,None]))
    def depth(x):
        return max(0.,-x[0])
    alt=math.fsum(abs(depth(row[j])-depth(row[j+1])-depth(r[0])+depth(r[1]))
                  for row,r in zip(q,ref,strict=True) for j in (0,2))/(2*len(q))
    assert abs(e-alt)<1e-12
    return e


def evaluate():
    check()
    with redirect_stdout(StringIO()):
        x,fold,ref,_,controls=study.inputs()
    archive=(base.ROOT/'fold-choice/scores.txt').read_text().splitlines()[1:]
    old={(int(k),name):(digest,np.array(vals,float),direction)
         for k,digest,name,*vals,direction in map(str.split,archive)}
    rows=(base.P/'weather.txt').read_text().splitlines()
    mae={r[1]:float(r[6]) for r in map(str.split,rows) if r[0]=='errors' and r[2]=='average'}
    coarse=error(controls['coarse'],ref)
    assert abs(coarse-mae['coarse'])<1e-10
    results=np.full((17,4,6,3),np.nan)
    for k,labels,digest in islice(score.assignments(),4):
        if k==0:
            np.testing.assert_array_equal(fold,labels)
        for seed in range(18023,18040):
            if seed==18023:
                for f in range(4):
                    tr=np.flatnonzero(labels!=f)
                    np.testing.assert_array_equal(features(x,tr,seed),study.features(x,tr))
            with patch.object(study,'features',lambda x,tr:features(x,tr,seed)):
                q=score.fit(x,ref,labels)
            out=base.score(base.energies(q,ref))
            a,b=(base.separate(state,ref) for state in q)
            independent=np.column_stack((a,b,b-a))
            np.testing.assert_allclose(out,independent,rtol=0,atol=1.01e-9)
            assert list(map(base.sign,out[:,2]))==list(map(base.sign,b-a))
            lo,hi=[error(state,ref) for state in q]
            if seed==18023:
                for name,row in zip(base.NAMES,out,strict=True):
                    ident,prior,sign=old[k,name]
                    assert ident==digest and sign==base.sign(row[2])
                    np.testing.assert_allclose(row,prior,atol=1.01e-9,rtol=0)
                if k==0:
                    np.testing.assert_allclose([lo,hi],[mae['main'],mae['both']],atol=1e-10,rtol=0)
            results[seed-18023,k]=np.vstack((out,[lo,hi,hi-lo]))
    assert np.isfinite(results).all()
    return coarse,results[1:]


def report(coarse,result):
    diff=result[...,2]
    print('seed partition',*NAMES,'main_error both_error')
    for i,grid in enumerate(result,18024):
        for k,cell in enumerate(grid):
            print(i,k,*(f'{v:.12f}' for v in [*cell[:,2],*cell[-1,:2]]))
    codes=np.vectorize(base.sign)(diff)
    for k in range(4):
        a=codes[:,k]
        print('joint',k,*(np.sum((a[:,0]=='L')&(a[:,j]=='H')&(a[:,j+1]=='H')) for j in (1,3)))
    print('metric lower tied higher mixed_seeds seed_share partition_share remainder_share')
    for j,name in enumerate(NAMES):
        a=codes[:,:,j]
        mixed=np.sum((a=='H').any(1)&(a=='L').any(1))
        parts=shares(diff[:,:,j])
        print(name,*(np.sum(a==v) for v in 'LTH'),mixed,
              *(['undefined']*3 if parts is None else [f'{y:.8f}' for y in parts]))
    print('coarse',f'{coarse:.12f}')
    for j,arm in enumerate(base.ARMS):
        a=np.vectorize(base.sign)(result[:,:,5,j]-coarse)
        print('vs_coarse',arm,*(np.sum(a==v) for v in 'LTH'))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report(*evaluate())
