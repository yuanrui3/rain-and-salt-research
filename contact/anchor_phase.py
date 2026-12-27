"""Transfer a fixed pair of calibration levels to other deterministic phases."""
from itertools import combinations,product
from math import sin,cos,tau
import numpy as np
from probe_noise import regions
from wash_alias import replay,reference

LEVELS = range(17)
FIXED = (5,13)
GROUPS = regions()['near']
EDGES = sorted({edge for group in GROUPS for edge in combinations(group,2)})
A,B = np.array(EDGES).T
COLORS = [(x+2*y)%5 for x,y in reference.POINTS]


def phase_codes(mode,seed):
    uv = np.repeat(replay.UV,17,axis=0)
    z = np.tile(np.arange(17)/16,221)
    primary = replay.evaluate(uv,z,seed,z>0,replay.NET,mode=mode)[:,3]
    phase = np.random.default_rng(seed).random(4)*tau
    waves = [(3.1,1.7),(-1.9,5.7),(7.9,-2.3),(6.4,8.2)]
    angles = [[tau*(a*(2*x+17)/34+b*(2*y+13)/26)+p
               for (a,b),p in zip(waves,phase,strict=True)] for x,y in reference.POINTS]
    s,c = [np.repeat([[fn(t) for t in row] for row in angles],17,axis=0) for fn in (sin,cos)]
    if mode=='neural':
        h = np.column_stack((s,c,2*z-1))
        for i in ('1','2','3'):
            h = np.einsum('ij,jk->ik',h,replay.NET['w'+i])+replay.NET['b'+i]
            if i!='3':
                h = np.tanh(h)
        detail = h[:,2]
    else:
        assert mode=='reference'
        height = .44*c[:,0]-.32*c[:,1]+.18*c[:,2]+.26*c[:,3]
        detail = .68*np.tanh(3.2*height+1.8*z-.9)+.22*c[:,2]*s[:,0]
    other = np.clip(.09+z*(.42+.16*detail.clip(-1.5,1.5)),.04,1.)
    np.testing.assert_allclose(primary,other,atol=1e-12,rtol=0,equal_nan=False)
    first,second = [np.floor(x*255+.5).astype(int).reshape(221,17) for x in (primary,other)]
    return first,int(np.count_nonzero(first!=second))


def conflicts(q):
    local = np.any(np.diff(np.sort(q,axis=1),axis=1)<=2,axis=1)
    same = abs(q[A]-q[B])>2
    cross = abs(q[A,:,None]-q[B,None,:])<=2
    cross[:,LEVELS,LEVELS] = False
    active = cross.any(axis=(1,2))
    return local,active,same


def example(q,edge):
    a,b = EDGES[edge]
    i,j = next((i,j) for i,j in product(LEVELS,repeat=2) if i!=j and abs(q[a,i]-q[b,j])<=2)
    x = q[a,[*FIXED,i]]
    y = q[b,[*FIXED,j]]
    common = (x+y)//2
    assert max(abs(x-common).max(),abs(y-common).max())<=1
    return a,b,i,j,*x,*y,*common


def pooled(masks):
    counts = np.bincount(masks,minlength=1<<17)
    unavoidable = counts[0]
    for k in LEVELS:
        blocks = counts.reshape(-1,2,1<<k)
        blocks[:,1] += blocks[:,0]
    avail = (1<<17)-1
    pairs = sum(counts[avail^(1<<a)^(1<<b)]==0 for a,b in combinations(LEVELS,2))
    for n in range(18):
        for choice in combinations(LEVELS,n):
            if counts[avail^sum(1<<k for k in choice)]==unavoidable:
                return pairs,unavoidable,choice
    raise AssertionError('subset')


def main():
    assert all(COLORS[a]!=COLORS[b] for a,b in EDGES)
    print('mode seed code_diff self conflicts fixed_left unavoidable successful_pairs')
    for mode in ('neural','reference'):
        all_masks = []
        results = {}
        for seed in range(100,133):
            q,diff = phase_codes(mode,seed)
            local,active,same = conflicts(q)
            residual = active&~same[:,FIXED].any(axis=1)
            masks = same[active].astype(int) @ (1<<np.arange(17))
            all_masks.extend(masks.tolist())
            pairs = sum((same[active,a]|same[active,b]).all() for a,b in combinations(LEVELS,2))
            if seed==100:
                assert (active.sum(),residual.sum(),pairs)==((969,0,22) if mode=='neural' else (977,0,21))
            print(mode,seed,diff,local.sum(),active.sum(),residual.sum(),(masks==0).sum(),pairs)
            results[seed] = int(residual.sum()),int(local.sum()),example(q,np.flatnonzero(residual)[0]) if residual.any() else ()
        worst = max(results,key=lambda k:results[k][0])
        print('fixed_pass',mode,sum(r+s==0 for r,s,_ in results.values()),'label_pass',sum(s==0 for _,s,_ in results.values()))
        print('worst',mode,worst,results[worst][0],*results[worst][2])
        pairs,lost,choice = pooled(all_masks)
        print('pooled',mode,pairs,lost,*choice)


if __name__=='__main__':
    main()
