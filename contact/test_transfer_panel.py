"""Recreate codes and count erasure-tolerant panels by failed projections."""
from itertools import product,combinations
from pathlib import Path
from math import tau,sin,cos
import numpy as np
from transfer_panel import S,make,study


def independent(root,seed):
    angles=np.random.default_rng(seed).random(4)*tau
    waves=[(3.1,1.7),(-1.9,5.7),(7.9,-2.3),(6.4,8.2)]
    result=[]
    with np.load(root/'materials/calibration.npz',allow_pickle=False) as model:
        for i,j in product((1,3,5,7),repeat=2):
            a=[p+tau*(x*i+y*j)/8 for p,(x,y) in zip(angles,waves)]
            f=np.arange(256)/255
            features=[sin(v) for v in a]+[cos(v) for v in a]
            x=np.array([features+[2*t-1] for t in f])
            for layer in '123':
                x=np.einsum('ij,jk->ik',x,model['w'+layer])+model['b'+layer]
                if layer!='3':
                    x=np.tanh(x)
            r=np.clip(.09+f*(.42+.16*np.clip(x[:,2],-1.5,1.5)),.04,1)
            result.append(r)
    return np.array(result)


def validate(root):
    summaries,joint,chosen=study(root)
    report=Path(__file__).with_name("PanelTransfer.md").read_text()
    sets=np.arange(65536)
    sizes=np.array([i.bit_count() for i in sets])
    shared=np.ones(65536,dtype=bool)
    for seed,count,worst,span,slack in summaries:
        rows,fields=make(root,seed)
        other=independent(root,seed)
        assert np.abs(fields-other).max()<1e-12<slack
        codes=np.floor(other*255+.5).astype(int)
        assert np.array_equal(codes,rows)
        delta=np.diff(codes,axis=1)
        def signatures(a,b):
            return np.stack([delta[:,i-a:i+b+1] for i in range(111,144)])
        # Any projection contained in a pair's agreement mask fails.
        # Disable all such projections by downward closure.
        invalid=np.zeros(65536,dtype=bool)
        observed=[]
        for a in range(3):
            words=signatures(a,2-a)
            for i,j in combinations(range(33),2):
                equal=np.all(words[i]==words[j],axis=1)
                invalid[int(equal@(2**np.arange(16)))]=True
            for bad in S:
                v=words[:,[k for k in S if k!=bad]]
                observed.append(len(np.unique(v,axis=0)))
        for k in range(16):
            layer=invalid.reshape(-1,2,2**k)
            layer[:,0]|=layer[:,1]
        safe=~invalid
        for k in range(16):
            safe&=~invalid[sets&~(1<<k)]
        assert np.sum(safe&(sizes==6))==count
        shared &= safe
        assert min(observed)==worst[0]
        _,a,b,bad,pair=worst
        if pair:
            i,j=pair
            assert np.array_equal(signatures(a,b)[i+16,[k for k in S if k!=bad]],
                                  signatures(a,b)[j+16,[k for k in S if k!=bad]])
        # Enumerate every reachable interval, including ones spanning
        # more than the candidate minimum. A path fails if a pair
        # differs at fewer than two surviving-panel candidates.
        paths={(0,0,0)}
        for _ in range(16):
            paths={(x+z,min(l,x+z),max(u,x+z)) for x,l,u in paths for z in (-1,0,1)}
        failures=[]
        for l,u in {(l,u) for x,l,u in paths}:
            words=signatures(-l,u)[:,list(S)]
            diff=np.any(words[:,None]!=words[None,:],axis=3).sum(axis=2)
            if diff[np.triu_indices(33,1)].min()<2:
                failures.append(u-l)
        assert max(failures)+1==span<=16
        assert f'| {seed} | {worst[0]} | {span} | {count} |' in report
        if seed!=100:
            assert worst[0]<33 and pair
            offsets=list(range(0,-a-1,-1))+list(range(-a+1,b+1))
            assert min(offsets)==-a and max(offsets)==b
            route=', '.join(map(str,offsets)).replace('-','−')
            lost=' and '.join(map(str,pair)).replace('-','−')
            assert f'| {seed} | {bad} | {route} | {lost} |' in report
        print(seed,count,worst,span)
    assert int(np.sum(shared&(sizes==6)))==joint
    n=min(sizes[shared])
    winners=[tuple(i for i in range(16) if mask&(1<<i)) for mask in sets[shared&(sizes==n)]]
    assert (n,len(winners),min(winners))==chosen
    assert joint==0 and chosen==(8,34,(0,1,2,3,4,8,11,13))
    assert '34 panels of eight' in report and '0, 1, 2, 3, 4, 8, 11 and 13' in report
    print('Joint',joint,chosen)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    validate(Path(__file__).resolve().parents[1])
