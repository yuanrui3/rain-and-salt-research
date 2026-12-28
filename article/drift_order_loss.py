"""Distinguish repeated decoded values from cancellation and tolerance."""
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from itertools import combinations
import numpy as np
from drift_order_fixed import HERE,CONFIG,encode,predictions,measure
from drift_order_folds import score,S
from drift_order_xy import reconstruct

PLAN = '4bb45e13ca057db3c5c3543f15eb60902fdf3fd210f9ded53384427d37a3a51a'
MODES = (*CONFIG,'half')
FINE = (8,16)


def kind(y):
    a,b,c,d = [[int(float(t)*(1<<149)) for t in v.flat] for v in y]
    if a==c and b==d:
        return 'schedule'
    if a==b and c==d:
        return 'history'
    return 'cancel' if all(i+l==j+k for i,j,k,l in zip(a,b,c,d,strict=True)) else 'tolerance'


def decoded(x):
    values,idx = np.unique(x[...,:2],return_inverse=True)
    for config in CONFIG:
        y,bad = encode(x,*config,values,idx)
        assert not bad
        yield config,y
    yield 'half',next(reconstruct(x.astype(np.float16).astype(np.float64)))[1]


def losses():
    with redirect_stdout(StringIO()):
        _,_,ref,_,_ = score.study.inputs()
    gates = S.smooth((S.packed(ref)[...,0]/255-.04)/.90)
    counts = (gates>0).sum(axis=1)
    assert np.bincount(counts).tolist()==[63,17,84]
    lost = {cfg:{} for cfg in MODES}
    new = Counter()
    for k,x,flags in predictions():
        delta = x[:,:,2]-x[:,:,3]-(x[:,:,0]-x[:,:,1])
        raw = np.sqrt(np.mean(np.sum(delta*delta,axis=-1),axis=-1))
        before = raw<=1e-12
        for cfg,y in decoded(x):
            _,after = measure(y,flags)
            new[cfg] += int(np.count_nonzero(before & ~after))
            for arm,i in zip(*np.nonzero(~before & after),strict=True):
                lost[cfg][k,int(arm),int(i)] = kind(y[arm,i]),int(counts[i]),float(raw[arm,i])
    return lost,new


def name(cfg):
    return cfg if cfg=='half' else '%d/%d'%cfg


def main():
    assert __debug__ and sha256((HERE/'DriftOrderLossPlan.md').read_bytes()).hexdigest()==PLAN
    lost,new = losses()
    print('scale/bits lost main both distinct schedule history cancel tolerance open2 max_rms pair new')
    for cfg,data in lost.items():
        kinds = Counter(row[0] for row in data.values())
        best = min(data,key=lambda key:(-data[key][2],key[2],key[0],key[1]),default=None)
        print(name(cfg),len(data),*(sum(j==a for k,j,i in data) for a in [0,1]),
              len({i for k,j,i in data}),*(kinds[t] for t in ['schedule','history','cancel','tolerance']),
              sum(v[1]==2 for v in data.values()),f'{data[best][2]:.12e}' if best else '-',
              best[2] if best else '-',new[cfg])
    print('left right intersect left_only right_only')
    for a,b in [*combinations([(1,16),(8,12),FINE],2),(FINE,'half')]:
        u,v = set(lost[a]),set(lost[b])
        print(name(a),name(b),len(u&v),len(u-v),len(v-u))
    print('assignment arm pair kind open original_rms')
    for (k,j,i),(why,c,rms) in sorted(lost[FINE].items()):
        print(k,['main','both'][j],i,why,c,f'{rms:.12e}')


if __name__=='__main__':
    main()
