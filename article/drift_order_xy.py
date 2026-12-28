"""Store two signed halves and reconstruct positive z on the inspected surface."""
from collections import Counter
from hashlib import sha256
import numpy as np
from drift_order_folds import HERE,predictions,paths,rms,describe

PLAN = 'd425c9c3d9540c18c7ff3a309ab7a5392f15128b4fe6f0c068ec7934faf86400'


def reconstruct(raw):
    xy = raw[...,:2].astype(np.float32)
    a = xy*xy
    r = np.float32(1)-(a[...,0]+a[...,1])
    if not np.isfinite(r).all() or r.min()<0:
        raise ValueError('outside disk')
    z = np.sqrt(r)
    assert r.dtype==z.dtype==np.float32
    for mode,v in [('xy',z),('xy_half',z.astype(np.float16))]:
        out = raw.copy()
        out[...,2] = v
        yield mode,out,float(r.min())


def main():
    assert __debug__ and sha256((HERE/'DriftOrderXYPlan.md').read_bytes()).hexdigest()==PLAN
    print('assignment path main both gap direction joint changed_z min_r max_error max_length_error')
    counts = Counter()
    for k,x,flags in predictions():
        assert x[...,2].min()>0
        p = dict(paths(x))
        ref = {name:describe(*rms(p[name]),flags) for name in ('base','wide')}
        for mode,v,r in reconstruct(p['raw']):
            row = describe(*rms(v),flags)
            changed = np.count_nonzero(v[...,2]!=p['raw'][...,2])
            err = np.linalg.norm(x-v,axis=-1).max()
            length = np.abs(np.linalg.norm(v,axis=-1)-1).max()
            print(k,mode,*(f'{z:.14e}' for z in row[:3]),*row[3:],changed,
                  *(f'{z:.12e}' for z in [r,err,length]))
            if k:
                for source,start in ref.items():
                    counts[mode,source,start[3]+row[3]] += 1
                    counts[mode,source,'joint'] += int(start[4]!=row[4])
    print('path source LL LT LH TL TT TH HL HT HH joint_changed')
    for mode in ('xy','xy_half'):
        for source in ('base','wide'):
            print(mode,source,*(counts[mode,source,a+b] for a in 'LTH' for b in 'LTH'),
                  counts[mode,source,'joint'])


if __name__=='__main__':
    main()
