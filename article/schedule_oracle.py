"""Retrospective timing bounds for fixed fitted arms and an oracle selector."""
from pathlib import Path
from hashlib import sha256
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'penalties'))
import trace as replay

PLAN = 'd6dfeeb0c4e618687d4898615b59871541eb6cba732a4806c5e86f30fc77b368'
FITS = ('endpoint','history','schedule','both','main','scaled')
FIELDS = ('ice_order','order_2s','rough_order','normal_order')


def errors(q,ref,fine):
    s = replay.SURFACE
    base = s.packed(ref)
    gate = s.smooth((base[...,0]/255-.04)/.90)
    actual = s.material(base[...,2]/255,gate,'reference')
    image = s.material(s.packed(q)[...,2]/255,np.tile(gate,(1,2)),'neural')

    def contrast(x):
        return x[:,::2]-x[:,1::2]
    ice = contrast(s.mm(q))
    diff = contrast(image)-contrast(actual)
    return np.stack([abs(ice-contrast(s.mm(ref))),abs(ice-contrast(s.mm(fine))),
                     abs(diff[...,3]).mean(axis=2),
                     np.linalg.norm(diff[...,:3],axis=-1).mean(axis=2)])


def collect():
    inputs = replay.record()
    replay.check(inputs,replay.fixture())
    result = {arm:errors(q,ref,fine) for arm,q,ref,fine in inputs[2]
              if arm in (*FITS,'coarse')}
    assert set(result)==set(FITS)|{'coarse'}
    assert all(z.shape==(4,164,2) and np.isfinite(z).all() for z in result.values())
    return result


def compare(a,b):
    shared = (a-b).mean(axis=0).min()
    paired = (a-b).min(axis=1).mean()
    x,y = a.min(axis=1),b.max(axis=1)
    gap = x-y
    assert gap.mean()<=paired+1e-15 and paired<=shared+1e-15
    return (shared,paired,gap.mean(),x.mean(),y.mean()),(int(sum(gap < -1e-9)),
           int(sum(abs(gap)<=1e-9)),int(sum(gap>1e-9)))


def report(data):
    print('field fit common per_pair separate best_fit worst_coarse lower tie higher')
    for i,key in enumerate(FIELDS):
        b = data['coarse'][i]
        for name in FITS:
            scores,counts = compare(data[name][i],b)
            print(key,name,*(f'{v:.12e}' for v in scores),*counts)
    print('field adaptive_gap',*FITS)
    for i,key in enumerate(FIELDS):
        v = np.stack([data[name][i].min(axis=1) for name in FITS])
        diff = v.min(axis=0)-data['coarse'][i].max(axis=1)
        print(key,f'{diff.mean():.12e}',*np.bincount(v.argmin(axis=0),minlength=6))


if __name__=='__main__':
    assert __debug__ and sha256((HERE/'ScheduleOraclePlan.md').read_bytes()).hexdigest()==PLAN
    report(collect())
