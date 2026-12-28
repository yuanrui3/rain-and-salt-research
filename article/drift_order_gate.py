"""Conditional coverage diagnostic on all the previously identified losses."""
from collections import Counter
from hashlib import sha256
from unittest.mock import patch
import numpy as np
from drift_order_folds import score,S,predictions,HERE
from drift_order_fixed import encode
from drift_order_xy import reconstruct

PLAN = '3d44e52802f549c2e9803adf826fa02a160930da13850739a4c6903642eac390'


def signatures():
    selected = {}
    for row in (HERE/'drift-order-loss.txt').read_text().splitlines()[16:]:
        k,arm,pair,kind,opened,mag = row.split()
        selected[int(k),('main','both').index(arm),int(pair)] = float(mag)
    assert len(selected)==30
    original = score.fit
    records = []
    def capture(x,ref,labels):
        states = original(x,ref,labels)
        g = S.smooth((S.packed(ref)[...,0]/255-.04)/.90)
        records.append((g,S.packed(states)[...,2]))
        return states
    with patch.object(score,'fit',capture):
        data = list(predictions())
    assert len(records)==len(data)==33
    keys = Counter()
    for (k,arm,pair),mag in selected.items():
        gates,codes = records[k]
        key = (pair,*map(float,gates[pair]),*map(int,codes[arm,pair]))
        x = data[k][1][arm,pair]
        np.testing.assert_allclose(read(key,False),x,rtol=0,atol=1e-15)
        assert abs(rms(x)-mag)<1e-16
        keys[key] += 1
    return keys


def read(key,full):
    pair,g,h,*codes = key
    gates = np.array([g,h,g,h])
    if full:
        gates = (gates>0).astype(float)
    return S.material(np.array(codes)/255.,gates,'neural')[...,:3]


def rms(x):
    v = (x[2]-x[3])-(x[0]-x[1])
    return float(np.sqrt(np.mean(np.sum(v*v,axis=1))))


def collide(x):
    return int(np.array_equal(x[:2],x[2:]))


def main():
    assert __debug__ and sha256((HERE/'DriftOrderGatePlan.md').read_bytes()).hexdigest()==PLAN
    keys = signatures()
    print('pair count wet_gate dry_gate we de wl dl wet_delta dry_delta positive_partial open_full')
    for key,n in sorted(keys.items()):
        p,g,h,a,b,c,d = key
        print(p,n,g.hex(),h.hex(),a,b,c,d,c-a,d-b,
              sum(0<v<1 for v in (g,h)),sum(v==1 for v in (g,h)))
    print('pair signature full delta_xy_wet delta_xy_dry raw fixed half fixed_collision half_collision fixed_lost half_lost')
    for j,key in enumerate(sorted(keys)):
        for full in [False,True]:
            x = read(key,full)
            fixed,bad = encode(x,8,16,*np.unique(x[...,:2],return_inverse=True))
            assert bad==0
            half = next(reconstruct(x.astype(np.float16).astype(np.float64)))[1]
            moves = np.max(abs(x[2:,:,:2]-x[:2,:,:2]),axis=(1,2))
            a,b,c = map(rms,(x,fixed,half))
            print(key[0],j,int(full),*(f'{v:.12e}' for v in (*moves,a,b,c)),
                  collide(fixed),collide(half),int(a>1e-12>=b),int(a>1e-12>=c))


if __name__=='__main__':
    main()
