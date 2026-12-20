"""Compare serialized material representations using the fixed eight-phase protocol."""
from pathlib import Path
import sys
import numpy as np
from storage import METHODS, layout, pack, reconstruct

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'materials'))
from ice import evaluate

PHASES = tuple(range(72814,72822))
COLUMNS = ('mid_deg','mid_r','clear_deg','clear_r','frost_deg','frost_r',
           'change_n','change_r','disk_count','clamp_count')


def reference(phase):
    t = (np.arange(128)+.5)/128
    uv = np.array(np.meshgrid(t,t)).reshape(2,-1).T
    a = np.stack([evaluate(uv,j/30,phase,1.,mode='reference') for j in range(31)])
    a = a.reshape(31,128,128,4)
    assert np.isfinite(a).all() and np.all(a[...,2]>0)
    np.testing.assert_allclose(np.linalg.norm(a[...,:3],axis=-1),1.,atol=1e-14,rtol=0.)
    return a


def project(x):
    if not np.isfinite(x).all():
        raise ValueError('nonfinite samples')
    radius2 = np.square(x[...,:2]).sum(-1)
    z = np.sqrt(np.maximum(0.,1.-radius2))
    n = np.concatenate((x[...,:2],z[...,None]),axis=-1)
    n /= np.linalg.norm(n,axis=-1,keepdims=True)
    r = x[...,2]
    return n,r.clip(0.,1.),int((radius2>1).sum()),int(((r<0)|(r>1)).sum())


def p95(x):
    return float(np.percentile(x,95,method='linear'))


def score(x,target):
    n,r,disk,clamp = project(x)
    truth = target[...,:3]
    diff = n-truth
    dr = r-target[...,3]
    deg = np.degrees(2*np.arcsin(np.clip(np.linalg.norm(diff,axis=-1)/2,0.,1.)))
    angle = np.degrees(np.arccos((n*truth).sum(-1).clip(-1.,1.)))
    # At zero separation acos can lose roughly a microdegree to rounding.
    np.testing.assert_allclose(deg,angle,atol=3e-6,rtol=0.)
    metrics = []
    for subset in (slice(1,None,2),0,-1):
        metrics.extend((p95(deg[subset]),p95(abs(dr[subset]))))
    metrics.extend([p95(np.linalg.norm(np.diff(diff[::2],axis=0),axis=-1)),
                    p95(abs(np.diff(dr[::2],axis=0))),disk,clamp])
    if not np.isfinite(metrics).all():
        raise ValueError('nonfinite errors')
    return tuple(metrics)


def decision(rows):
    a,b = (np.array([rows[i,name][:2] for i in PHASES])
           for name in ('centred','anchored'))
    wins = int((a<b).all(axis=1).sum())
    maxima = a.max(axis=0),b.max(axis=0)
    passed = wins>=7 and bool((maxima[0]<=maxima[1]).all())
    return wins,maxima,passed


def run():
    print('method used padded')
    for name in METHODS:
        print(name,*layout(name,128,128)[2:])
    print('phase method',*COLUMNS)
    rows = {}
    for i in PHASES:
        y = reference(i)
        keys = y[::2][...,[0,1,3]]
        for name in METHODS:
            data = pack(keys,name)
            estimate = reconstruct(data,name,128,128)
            values = score(estimate,y)
            rows[i,name] = values
            print(i,name,*(f'{v:.12f}' for v in values[:8]),*values[8:])
    wins,maxima,passed = decision(rows)
    print('joint_wins',wins)
    for label,v in zip(('centred','anchored'),maxima):
        print('worst',label,*(f'{u:.12f}' for u in v))
    print('advance_centred' if passed else 'retain_anchored_direct')


if __name__=='__main__':
    run()
