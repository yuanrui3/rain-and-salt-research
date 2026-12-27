"""Matched candidate bank with positive risk in both materials."""
from itertools import product
from math import fsum
import numpy as np
from anchor_phase import EDGES,phase_codes,replay
from anchor_action import scalar,actions
from action_risk import ACTIONS,CHANNELS,close


def material(mode,seed):
    codes,diff = phase_codes(mode,seed)
    assert diff==0
    z = np.tile(np.arange(17)/16,221)
    raw = replay.evaluate(np.repeat(replay.UV,17,axis=0),z,seed,z>0,replay.NET,mode=mode)
    expected = [scalar(mode,seed,s,k) for s,k in product(range(221),range(17))]
    np.testing.assert_allclose(raw,expected,rtol=0,atol=1e-12)
    y = np.column_stack((z*16,raw[:,3],raw[:,:3])).reshape(221,17,5)
    after = np.array([actions(i) for i in range(17)])
    return codes,y[:,after]-y[:,:,None,:]


def prepare(data,a,b,i,j):
    codes,effects = data
    x = np.stack([codes[a,5],codes[a,13],codes[a,i]])
    y = np.stack([codes[b,5],codes[b,13],codes[b,j]])
    u,v = effects[a,i],effects[b,j]
    gap = (u-v)**2
    return x,y,u,v,np.stack([gap[:,:,0],gap[:,:,1],gap[:,:,2:].sum(axis=2)],axis=2)


def overlap(x,y,r,n):
    dx = x[-n:]-y[-n:]
    size = np.maximum(2*r+1-abs(dx),0)
    assert np.array_equal(size,sum((abs(dx+k)<=r).astype(int) for k in range(-r,r+1)))
    return size.prod(axis=0)


def explicit(data,t,k,c):
    x,y,u,v,_ = data
    shared = [set(range(i-2,i+3))&set(range(j-2,j+3)) for i,j in zip(x[:,t],y[:,t],strict=True)]
    sl = [slice(0,1),slice(1,2),slice(2,5)][c]
    a,b = u[t,k,sl],v[t,k,sl]
    mid = (a+b)/2
    return fsum(float(((a-mid)**2+(b-mid)**2).sum())/250 for _ in product(*shared))


def main():
    assert EDGES==sorted(set(EDGES)) and all(a<b for a,b in EDGES)
    bank = [(a,b,i,j) for a,b in EDGES for i in range(17) for j in range(17) if abs(i-j)==1]
    assert len(bank)==32*len(EDGES)
    coords = np.array(bank).T
    witness = None
    for seed in (142,251):
        l,m = [prepare(material(mode,seed),*coords) for mode in ('neural','reference')]
        for r,n in product((1,2),(1,3)):
            p,q = [overlap(z[0],z[1],r,n) for z in (l,m)]
            den = 2*(2*r+1)**n
            both = (p>0)&(q>0)
            use = both&(p!=q)
            masks = [(p==0)&(q==0),(p==0)&(q>0),(p>0)&(q==0),
                     both&(p==q),both&(p<q),both&(p>q)]
            assert np.all(sum(h.astype(int) for h in masks)==1)
            print('bank',seed,r,n,*(h.sum() for h in masks))
            if not use.any():
                print('empty',seed,r,n)
                continue
            print('mean_id_delta',seed,r,n,f'{(p[use]-q[use]).mean()/den:.12e}')
            x = l[4]*p[:,None,None]/(2*den)
            y = m[4]*q[:,None,None]/(2*den)
            tie = abs(x-y)<=np.maximum(1e-24,1e-12*np.maximum(x,y))
            rev = use[:,None,None]&~tie&((p<q)[:,None,None]!=(x<y))
            assert not rev[:,:,0].any()
            for k,c in product(range(4),range(3)):
                count = rev[:,k,c].sum()
                tied = tie[use,k,c].sum()
                delta = (x[use,k,c]-y[use,k,c]).mean()
                print('loss',seed,r,n,ACTIONS[k],CHANNELS[c],count,tied,use.sum()-count-tied,f'{delta:.12e}')
            if witness is None and (r,n)==(2,3) and rev.any():
                t,k,c = np.argwhere(rev)[0]
                for data,risk in [(l,x),(m,y)]:
                    assert close(explicit(data,t,k,c),risk[t,k,c])
                witness = [seed,*bank[t],ACTIONS[k],CHANNELS[c],p[t],q[t],den,
                           f'{x[t,k,c]:.12e}',f'{y[t,k,c]:.12e}']
    print('first',*(witness or ['none']))


if __name__=='__main__':
    main()
