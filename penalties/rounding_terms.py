"""Separate residual size from alignment in registered schedule changes."""
from decimal import Decimal as D, localcontext
from unittest.mock import patch
import numpy as np
import timing_precision as prior

CHANNELS = (('rough',slice(3,4)),('normal',slice(0,3)))


def terms(c,b):
    if (c.shape!=b.shape or c.ndim!=4 or c.shape[1]!=4 or c.shape[2]==0
            or c.shape[3] not in (1,3) or not np.isfinite(c).all() or not np.isfinite(b).all()):
        raise ValueError('expected two finite aligned fields')
    def contrast(x):
        return (x[:,2]-x[:,3])-(x[:,0]-x[:,1])
    x,y = contrast(c),contrast(b)
    r = y-x
    def dot(u,v):
        return np.sum(u*v,axis=2).mean(axis=1)
    z = np.column_stack((dot(x,x),dot(r,r),2*dot(x,r),dot(y,y)))
    np.testing.assert_allclose(z[:,:3].sum(axis=1),z[:,3],rtol=1e-12,atol=1e-21)
    return z


def independent(c,b):
    def cells(x):
        for site in zip(*x,strict=True):
            for values in zip(*site,strict=True):
                a,d,f,g = (D(float(v)) for v in values)
                yield (f-a)-(g-d)
    output = []
    for left,right in zip(c,b,strict=True):
        continuous = residual = cross = packed = D(0)
        for x,y in zip(cells(left),cells(right),strict=True):
            continuous += x*x
            residual += (y-x)**2
            cross += (2*x*y-2*x*x)
            packed += y*y
        output.append([z/c.shape[2] for z in (continuous,residual,cross,packed)])
    return np.array(output,dtype=object)


def rms(z):
    return np.sqrt(np.column_stack((z[:,0],z[:,3],z[:,0]+z[:,1])))


def check_pair(fields):
    low,high = [terms(*pair) for pair in fields]
    direction = prior.s.direction(rms(high),rms(low))
    with localcontext() as ctx:
        ctx.prec = 60
        a,b = [independent(*pair) for pair in fields]
        for original,check in ((low,a),(high,b),(high-low,b-a)):
            np.testing.assert_allclose(original,check.astype(float),atol=1e-17,rtol=1e-11)
        def roots(x):
            return np.array([[u.sqrt(),v.sqrt(),(u+r).sqrt()] for u,r,_,v in x],dtype=object)
        delta = roots(b)-roots(a)
        eps = D(1.e-9)
        assert np.array_equal(direction,(delta>eps).astype(int)-(delta < -eps).astype(int))
    return low,high,direction


def replay():
    captured = {}
    original = prior.enc.evaluate
    def evaluate(callback):
        def collect(labels,fields,ref,t,pred,truth,config):
            if truth=='byte':
                assert (pred,config) not in captured
                captured[pred,config] = tuple(fields[m][1] for m in prior.enc.MODELS)
            callback(labels,fields,ref,t,pred,truth,config)
        return original(collect)
    with patch.object(prior.enc,'evaluate',evaluate):
        labels,keep = prior.replay()
    assert len(captured)==8 and keep.sum()==1
    for config in prior.s.ident.CONFIGS:
        both = np.ones((164,2),dtype=bool)
        for j,(name,col) in enumerate(CHANNELS,1):
            fields = [(c[...,col],b[...,col]) for c,b in zip(
                captured['continuous',config],captured['byte',config],strict=True)]
            low,high,d = check_pair(fields)
            for pos,p in enumerate(('continuous','byte')):
                assert np.array_equal(d[:,pos],labels[p,'byte',config][:,j,0])
            flip = (d[:,0]==-1)&(d[:,1]==1)
            retain = flip & (d[:,2]==1)
            both &= np.column_stack((flip,retain))
            assert flip[keep].all()
            yield config,name,(high-low)[keep][0],int(d[keep,2][0]),np.array(
                [*rms(low)[keep][0,:2],*rms(high)[keep][0,:2]]),int(flip.sum()),int(retain.sum())
        yield config,'joint',None,None,None,*map(int,both.sum(axis=0))


def report():
    for config,name,gaps,sign,values,n,k in replay():
        if name!='joint':
            print('terms',*config,name,*[f'{v*1e12:.6f}' for v in gaps],'LTH'[sign+1])
            if config==prior.s.ident.CONFIGS[0]:
                print('rms',name,*[f'{v*1e6:.6f}' for v in values])
        print('counts',*config,name,n,k)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
