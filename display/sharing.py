"""Pure lighting assignments and outer bounds for shared mixtures."""
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'sensitivity'))
import transfer as t

EPS = 1e-10


def blocks(d, count):
    return d.reshape(count,-1,d.shape[-1])


def pure(d,count):
    y = blocks(d,count)
    costs = y.mean(axis=1)
    results = []
    for choice in (costs.argmin(axis=1),costs.argmax(axis=1)):
        score = costs[np.arange(count),choice].mean()
        direct = np.take_along_axis(y,choice[:,None,None],axis=2)
        t.check(direct.mean(),score)
        results.append(score)
    return tuple(results)


def support(a,b):
    s = np.sign(b.sum(axis=-1,keepdims=True))
    value = abs(a)-s*b
    correction = np.where(s==0,abs(b),np.where(s*b<0,2*abs(b),0.))
    t.check(value,(abs(a)-abs(b))+correction)
    return value


def upper(d,count):
    return blocks(d,count).mean(axis=1).max(axis=1).mean()


def inside(inner,outer):
    assert outer[0]-EPS<=inner[0]<=inner[1]+EPS and inner[1]<=outer[1]+EPS


def intervals(a,b):
    assert a.ndim==3 and a.shape==b.shape
    nights,sites,_ = a.shape
    sizes = [1,nights,nights*sites]
    singles = [pure(abs(a)-abs(b),n) for n in sizes]
    up,down = support(a,b),support(b,a)
    mixtures = [(-upper(down,n),upper(up,n)) for n in sizes[:2]]
    inside(singles[0],singles[1])
    inside(singles[1],singles[2])
    inside(mixtures[0],mixtures[1])
    for i in range(2):
        inside(singles[i],mixtures[i])
    return singles+mixtures


def decision(gap,outer,pure_range):
    if abs(gap)<=EPS:
        return 'raw_tie'
    if (gap<0 and pure_range[1]>EPS) or (gap>0 and pure_range[0]<-EPS):
        return 'reversed'
    if (gap<0 and outer[1]<-EPS) or (gap>0 and outer[0]>EPS):
        return 'stable'
    return 'unresolved'


def report(keys,a,b,old):
    raw = t.mae(a)-t.mae(b)
    ranges = intervals(a,b)
    previous = old.pop(keys)
    t.check(raw,previous[0])
    inside(ranges[2],previous[1:])
    inside((raw,raw),ranges[0])
    output = [*keys, f'{raw:.13f}']
    for i,r in enumerate(ranges):
        output.extend([f'{r[0]:.13f}',f'{r[1]:.13f}',decision(raw,r,ranges[i%3])])
    return ' '.join(output)


def run():
    scores = {}
    for line in (HERE.parent/'sensitivity'/'transfer.txt').read_text().splitlines():
        f = line.split()
        if f[0]=='cell' and f[1]!='step':
            scores[tuple(f[1:5])] = float(f[6])
    old = {tuple(f[:4]):tuple(map(float,f[4:7])) for f in
           map(str.split,(HERE/'mixtures.txt').read_text().splitlines()[1:])}
    assert len(scores)==36 and len(old)==24
    replay = t.base.inputs()
    table = t.base.trial.fit(*t.base.trial.training())
    lines = []
    for step in (2,10):
        y = replay[step]
        estimates = dict(t.forecast(step,y),Replay=y)
        ref = t.checked_contrast(t.shade(t.study.material(y,'reference'))[0])
        assert ref.shape==(512,64,12)
        residual = {}
        for arm in t.ARMS:
            p = estimates[arm]
            for method,surface in [('analytic',t.study.material(p,'reference')),
                                   ('table',t.base.trial.table_surface(p,t.study.IDS,table)),
                                   ('neural',t.study.material(p,'neural'))]:
                error = t.checked_contrast(t.shade(surface)[0])-ref
                for name,sl in t.GROUPS.items():
                    e = error[...,sl]
                    t.check(t.mae(e),scores.pop((str(step),name,arm,method)))
                    residual[name,arm,method] = e
        for name in t.GROUPS:
            for method in t.MODES:
                key = (str(step),name,'forecast',method)
                lines.append(report(key,residual[name,'Combined',method],
                                    residual[name,'WeatherFlag',method],old))
            for arm in t.ARMS:
                key = (str(step),name,'material',arm)
                lines.append(report(key,residual[name,arm,'table'],
                                    residual[name,arm,'neural'],old))
    assert len(lines)==24 and not scores and not old
    print('step group family fixed raw then lower upper decision for each of',
          'global night site global_mix night_mix')
    print(*lines,sep='\n')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
