"""Whole-pair influence on the preferred single refinement."""
from math import fsum
import numpy as np
import event_repair as er

EPS = 1e-9
NAMES = {0:'None',1:'P',2:'W',4:'D',8:'S'}


def minima(advantages):
    if not len(advantages) or not np.isfinite(advantages).all():
        raise ValueError('require finite advantages')
    ordered = sorted(map(float,advantages))
    return [fsum(ordered[:n])/n for n in range(len(ordered),0,-1)]


def thresholds(values):
    return (next((i for i,v in enumerate(values) if v<=EPS),None),
            next((i for i,v in enumerate(values) if v< -EPS),None))


def compare(oracle=None):
    source = er.rollout.generate('train')
    z,e,_ = er.study.select(*source)
    for f,c in er.summary.SETTINGS:
        target,paths = er.paths(z,e,f,c)
        def contrast(y):
            h = np.clip(-y[...,0],0,None).reshape(-1,164,2)
            return h[:,:,0]-h[:,:,1]
        t = contrast(target)
        losses = {m:abs(contrast(paths[m])-t).mean(axis=0) for m in NAMES}
        best = min(losses,key=lambda m:fsum(losses[m]))
        assert best==(4 if c==3600 else 1)
        for m in NAMES:
            if m==best:
                continue
            v = losses[m]-losses[best]
            curve = minima(v)
            assert len(v)==164 and curve[0]>EPS
            if oracle:
                oracle(v,curve,target,paths[m],paths[best])
            wins,defeats = int(sum(v>EPS)),int(sum(v< -EPS))
            yield (f,c,NAMES[best],NAMES[m],wins,164-wins-defeats,defeats,
                   *thresholds(curve),curve[0],curve[1])


def run(oracle=None):
    for *ids,mean,without in compare(oracle):
        print(*ids,f'{1000*mean:.9f}',f'{1000*without:.9f}')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
