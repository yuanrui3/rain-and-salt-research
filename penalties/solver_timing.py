"""Compare both fitted corrections with the physical solver on identical inputs."""
from decimal import localcontext
from unittest.mock import patch
import numpy as np
import timing_decimal as dec
import timing_identity as ident

mix = ident.m
measure = mix.prior.measure
ARMS = (('both','main'),('both','coarse'),('main','coarse'))


def scores(p,t):
    pair = p[:,::2]-p[:,1::2]
    residual = pair-(t[:,::2]-t[:,1::2])
    drift = np.sqrt(np.mean(np.sum((pair[:,0]-pair[:,1])**2,axis=-1),axis=-1))
    err = np.linalg.norm(residual,axis=-1).mean(axis=-1)
    return np.column_stack((drift,err[:,1],err[:,0],err.mean(axis=1)))


def direction(a,b):
    return ((a-b)>mix.TOL).astype(int)-((b-a)>mix.TOL).astype(int)


def labels(rows):
    return tuple(''.join('LTH'[int(x)+1] for x in row[:3]) for row in rows)


def flags(d):
    thickness = d[:,0,:]
    mean = (thickness[:,0]==-1)&(thickness[:,3]==-1)
    every = (thickness[:,:3]==-1).all(axis=1)
    shading = d[:,1:,:]
    equal = mean & (shading[:,:,[0,3]]==1).all(axis=(1,2))
    robust = every & (shading[:,:,:3]==1).all(axis=(1,2))
    return np.stack((mean,every,equal,robust),axis=1)


def decimal_scores(q,f,ref,target):
    def cells(rows,images):
        yield list(map(dec.ice,rows))
        for channels in ([3],[0,1,2]):
            yield [dec.material(site,channels) for site in images]
    result = []
    for a,b in zip(cells(q,f),cells(ref,target),strict=True):
        d,e,l = dec.evaluate(a,b)
        result.append([d,l,e,(l+e)/2])
    return np.asarray(result,dtype=object)


def report():
    capture = measure.measure()
    mix.prior.verify(capture,measure.report(capture))
    with patch.object(measure,'measure',return_value=capture):
        keep = np.array([r[0] for r in ident.decisions()])
    assert keep.sum()==1
    ref,_,target,cases = capture
    def ice(x):
        return np.maximum(-x[...,0,None,None],0)
    results = {pair:[] for pair in ARMS}
    for config in ident.CONFIGS:
        values,oracle = {},{}
        for arm in measure.ARMS:
            q,_,_,views = cases[arm]
            f = views[config][0]
            values[arm] = np.stack([scores(ice(q),ice(ref)),
                scores(f[...,3:],target[...,3:]),scores(f[...,:3],target[...,:3])],axis=1)
            with localcontext() as ctx:
                ctx.prec = 60
                oracle[arm] = np.stack([decimal_scores(*row) for row in zip(q,f,ref,target,strict=True)])
            np.testing.assert_allclose(values[arm],oracle[arm].astype(float),atol=1e-12,rtol=0)
        for a,b in ARMS:
            d = direction(values[a],values[b])
            with localcontext() as ctx:
                ctx.prec = 60
                delta = oracle[a]-oracle[b]
                assert np.array_equal(d,(delta>dec.TOL).astype(int)-(delta < -dec.TOL).astype(int))
            counts = flags(d)
            assert np.array_equal(d,-direction(values[b],values[a]))
            assert not np.any(counts[:,3]&~counts[:,2])
            results[a,b].append(counts)
            print(a,b,*config,*labels(d[keep][0]),*counts.sum(axis=0))
    for pair,blocks in results.items():
        common = np.stack(blocks).all(axis=0)
        if pair==ARMS[0]:
            assert np.array_equal(common[:,3],keep) and common[:,2].sum()==5
        if pair==ARMS[1]:
            assert common[:,0].sum()==2
        print(*pair,'all',*common.sum(axis=0))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
