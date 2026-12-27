"""Exact deletion counts on the replayed branch errors, holding predictions fixed."""
from fractions import Fraction
from math import fsum
import numpy as np
import event_repair as er
from event_influence import EPS,minima,thresholds

BASE = er.study.ROOT/'inheritance'
LABELS = ('early','late','mean')


def losses(target,paths,f,c):
    def contrast(x):
        ice = np.maximum(-x[...,0],0.)
        return ice[...,0::2]-ice[...,1::2]
    truth = contrast(target)
    data = {}
    scores = (BASE/'results.txt').read_text().splitlines()
    for name,m in [('CC',0),('CF',8),('FC',7)]:
        entry, = [x.split() for x in scores if x.startswith(f'errors {f} {c} ice {name} ')]
        err = np.abs(contrast(paths[m])-truth)
        assert err.shape==(2,164)
        np.testing.assert_allclose(err.mean(axis=1),list(map(float,entry[7:9])),atol=1e-9,rtol=0)
        data[name] = np.vstack([err,err.mean(axis=0)])
    return data


def summarize(check=None):
    z,e,_ = er.study.select(*er.rollout.generate('train'))
    bounds = [line.split() for line in (BASE/'omissions.txt').read_text().splitlines()[1:]]
    for f,c in er.summary.SETTINGS:
        target,paths = er.paths(z,e,f,c)
        data = losses(target,paths,f,c)
        if check:
            check(z,e,f,c,target,paths,data)
        for j,label in enumerate(LABELS):
            printed = [r for r in bounds if r[:3]==[str(f),str(c),label]]
            assert len(printed)==(2 if j<2 else 0)
            for col,name in enumerate(('CC','CF')):
                v = data[name][j]-data['FC'][j]
                curve = minima(v)
                stop,flip = thresholds(curve)
                floor = curve[20 if c==3600 else 14]
                assert floor>EPS and all(curve[int(r[8+col])]>EPS for r in printed)
                share = None
                if name=='CF' and j<2:
                    wins = sorted((x for x in v if x>EPS),reverse=True)
                    assert len(wins)>=5
                    share = fsum(wins[:5])/fsum(wins)
                    assert all(share<=float(Fraction(r[12])) for r in printed)
                yield f,c,label,name,stop,flip,1000*floor,share


def run(check=None):
    for *ids,floor,share in summarize(check):
        value = '-' if share is None else f'{100*share:.6f}'
        print(*ids,f'{floor:.9f}',value)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
