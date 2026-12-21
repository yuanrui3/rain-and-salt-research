"""Replay both possible ranks, then combine losses with common cut positions."""
from fractions import Fraction as F
import sys
import numpy as np
from transfer import RULES,total
from slack_score import folds,encode,windows,fit,load,ROOT,grid
from slack_report import parse,HERE

sys.path[:0] = [str(ROOT),str(ROOT/'forecast'),str(ROOT/'coupled')]
from forecast import audit
from forecast.model import predict
from coupled.run import surface


def losses(y,p,ids):
    shape = (len(ids),2,2)
    assert y.shape==p.shape==shape
    a = surface(y,ids,'reference',None)
    b = surface(p,ids,'neural',None)
    def errors(u,v,x,z):
        frost = abs((v[:,:,1]-v[:,:,0])-(u[:,:,1]-u[:,:,0]))
        e = (z[:,:,1]-z[:,:,0])-(x[:,:,1]-x[:,:,0])
        return np.stack([frost,abs(e[...,3]).mean(-1),
                         np.linalg.norm(e[...,:3],axis=-1).mean(-1)],axis=-1)
    result = errors(y,p,a,b)
    np.testing.assert_allclose(result,errors(*(v[:,:,::-1] for v in (y,p,a,b))),atol=1e-14,rtol=0)
    return result.reshape(-1,3)


def candidates(weather,z,y,train,test,ranges):
    lo,hi = ([p[j] for p in ranges] for j in (0,1))
    lower = np.searchsorted(hi,z,side='right')
    higher = np.searchsorted(lo,z,side='right')
    assert np.array_equal(lower[train],higher[train])
    assert np.all((higher-lower>=0)&(higher-lower<=1))
    def features(which,rank):
        labels = rank[which].reshape(-1,1)
        return np.column_stack([weather[which].reshape(-1,19),labels,np.zeros_like(labels)])
    x = features(train,lower)
    query = np.vstack([features(test,rank) for rank in (lower,higher)])
    target = y[train].reshape(-1,2)
    preds = predict(x,target,query)
    svd = audit.solve(np.vstack([x,query]),target,np.arange(len(x)),np.arange(len(x),len(x)+len(query)))
    np.testing.assert_allclose(preds,svd,atol=1e-8,rtol=0)
    u,v = preds.reshape(2,len(test),2,2)
    same = lower[test]==higher[test]
    np.testing.assert_allclose(u[same],v[same],atol=1e-12,rtol=0)
    a,b = [losses(y[test],p,np.asarray(test)) for p in (u,v)]
    np.testing.assert_allclose(a[same.ravel()],b[same.ravel()],atol=1e-12,rtol=0)
    b[same.ravel()] = a[same.ravel()]
    return a,b


def step_inputs(nights,ends,j):
    w,z,y,_ = audit.read(ROOT/('finer.jsonl','pairs.jsonl')[j])
    np.testing.assert_array_equal(y.reshape(512,2,2),ends[j])
    np.testing.assert_array_equal(w[::2],w[1::2])
    np.testing.assert_array_equal(z,[arm[j] for pair in nights for arm in pair])
    return w.reshape(512,2,19),np.array(list(map(grid,z))).reshape(512,2),np.array(ends[j])


def run(nights,ends,prior):
    samples = [step_inputs(nights,ends,j) for j in (0,1)]
    pooled = {name:[[F(0)]*3 for _ in range(2)] for name in RULES}
    for f,(train,test) in enumerate(folds()):
        ranges = fit(windows(encode(nights,train)))
        assert len(ranges)<=31 and [u for l,u in ranges]==prior[2][f,'upper']
        ticks = np.concatenate([z[test].ravel() for _,z,_ in samples])
        low,high = [np.concatenate(pair) for pair in zip(*(candidates(*data,train,test,ranges)
                                                          for data in samples),strict=True)]
        paths,objectives = total(ticks.tolist(),ranges,low,high)
        original = np.searchsorted(paths['upper'],ticks,side='right')
        for name,path in paths.items():
            codes = np.searchsorted(path,ticks,side='right')
            changes = codes-original
            assert np.all((changes==0)|(changes==1))
            data = np.where(changes[:,None],high,low).reshape(2,256,3)
            combined = []
            for j,rows in enumerate(data):
                values = [sum(map(F,col),F(0)) for col in rows.T]
                combined.append(values)
                if name in ('upper','middle'):
                    assert list(path)==prior[2][f,name]
                    a,b = codes.reshape(2,128,2)[j].T
                    assert int((a==b).sum())==prior[1][f,name][1+2*j]
                    assert values[0]/256+F(1,10**10)>=prior[1][f,name][2+2*j]
                for k,val in enumerate(values):
                    pooled[name][j][k] += val/1024
            assert tuple(map(sum,zip(*combined,strict=True)))==objectives[name]
            yield 'fold',f,name,','.join(map(str,path)),*(v/256 for row in combined for v in row)
    joint = {}
    for name,(a,b) in pooled.items():
        joint[name] = [(x+y)/2 for x,y in zip(a,b,strict=True)]
        yield 'joint',name,*a,*b,*joint[name]
    gaps = [joint['frost_then_'+n+'_min'][i]-joint[n+'_min'][i]
            for i,n in ((1,'rough'),(2,'normal'))]
    assert min(gaps)>=0
    yield 'gap',*gaps,'pass' if min(gaps)>F(1,10**12) else 'fail'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    prior = parse((HERE/'slack.txt').read_text().splitlines())
    for row in list(run(*load(ROOT,512),prior)):
        print(*row)
