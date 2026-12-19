"""Post hoc influence of one phase or direction on the paired material ranking."""
from pathlib import Path
import math
import numpy as np
import transfer as t

EPS = 1e-10


def sign(a):
    return np.where(abs(a)<=EPS,0,np.sign(a)).astype(int)


def fmt(items):
    return ' '.join(f'{x:.12f}' for x in items)


def signed(material):
    image = t.shade(material)[0]
    interaction = t.checked_contrast(image)
    # Scalar sums use both extreme probe indices in every night and direction.
    for i in range(512):
        for point in (0,63):
            a,b,c,d = image[i,:,:,point].reshape(4,12)
            for k in range(12):
                direct = math.fsum((b[k],c[k],-a[k],-d[k]))
                assert abs(direct-interaction[i,point,k])<=EPS
    return interaction


def omit(values,axis,labels):
    arranged = np.moveaxis(values,axis,0)
    levels = np.unique(labels)
    assert len(labels)==len(arranged) and len(levels)>1
    direct,means = [],[]
    for level in levels:
        selected = arranged[labels==level]
        keep = arranged[labels!=level]
        means.append(selected.mean())
        direct.append(keep.mean())
        t.check(direct[-1],(values.sum()-selected.sum())/keep.size)
    t.check(np.mean(means),values.mean())
    t.check(direct,(np.sum(means)-np.array(means))/(len(means)-1))
    return np.array(means),np.array(direct)


def count(values,base):
    codes = sign(values)
    result = (int(np.sum((codes==base)&(codes!=0))),int(np.sum(codes==0)),
              int(np.sum((codes!=base)&(codes!=0))))
    assert sum(result)==len(values)
    return result


def describe(tag,delta,reference):
    assert delta.shape in ((512,8),(512,4))
    assert np.isfinite(delta).all()
    nights = delta.mean(axis=1)
    mean = nights.mean()
    assert abs(mean-reference)<=1.1e-10
    base = int(sign(mean))
    assert base!=0, 'published full cell has no strict sign'
    phases = np.arange(512)%4
    lights = np.arange(delta.shape[1])
    stable = True
    for label,axis,levels in [('phase',0,phases),('light',1,lights)]:
        groups,remaining = omit(delta,axis,levels)
        counts = count(remaining,base)
        stable &= counts[0]==len(groups)
        print('means',tag,label,fmt(groups))
        print('omit',tag,label,fmt([min(remaining),max(remaining)]),*counts)
        print('retained',tag,label,fmt(remaining))
    print('cell',tag,fmt([mean,np.median(nights)]),*count(nights,-1),stable)


def run():
    rows = Path(__file__).with_name('transfer.txt').read_text().splitlines()[1:]
    earlier = {tuple(a[1:5]):float(a[6]) for a in map(str.split,rows) if a[0]=='cell'}
    assert len(earlier)==36
    states = t.base.inputs()
    table = t.base.trial.fit(*t.base.trial.training())
    print('cell step group state mean median neural_lower tied neural_higher stable')
    print('omit step group state type minimum maximum preserved tied reversed')
    for step in (2,10):
        y = states[step]
        target = signed(t.study.material(y,'reference'))
        preds = dict(t.forecast(step,y),Replay=y)
        for arm in t.ARMS:
            p = preds[arm]
            network = signed(t.study.material(p,'neural'))
            lookup = signed(t.base.trial.table_surface(p,t.study.IDS,table))
            neural_error,table_error = abs(network-target),abs(lookup-target)
            for group,subset in t.GROUPS.items():
                a,b = [e[...,subset] for e in (neural_error,table_error)]
                key = (str(step),group,arm)
                neural,fit = [earlier[(*key,m)] for m in ('neural','table')]
                t.check([a.mean(),b.mean()],[neural,fit])
                describe(' '.join(key),(a-b).mean(axis=1),neural-fit)
    print('PASS scalar interactions, full scores, group means and both omission calculations')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
