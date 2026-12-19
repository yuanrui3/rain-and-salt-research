"""Compare squared residuals, feasibility and clipped uniform likelihood."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'exposure'))
import study as sim


def counts(y, b, n):
    feasible = abs(y-b) <= n
    return np.where(feasible, np.where(y == 0, n+1-b,
                    np.where(y == 255, n+1-(255-b), 1)), 0)


def middle(mask):
    return (mask.cumsum(-1) >= (mask.sum(-1,keepdims=True)+1)//2).argmax(-1)


def rank(query, bank, n):
    sse = sim.invert(query, bank, False)
    y = query.reshape(*query.shape[:2],-1).astype(np.int16)
    b = bank.reshape(*bank.shape[:2],-1).astype(np.int16)
    # With at most nine bytes and n <= 3, even 4**9 fits in int32.
    assert n in (0,1,3) and y.shape[-1] <= 9
    weights = np.ones((*y.shape[:2],b.shape[1]), dtype=np.int32)
    for j in range(y.shape[-1]):
        weights *= counts(y[:,:,None,j], b[:,None,:,j], n)
    miss = weights.max(-1)==0
    feasible = np.where(miss,sse,middle(weights>0))
    like = np.where(miss,sse,middle(weights==weights.max(-1,keepdims=True)))
    for i,k in ((0,0),(len(y)-1,y.shape[1]-1)):
        # Direct perturbation counts, direct SSE and explicit sorted ties.
        x = b[i].astype(np.int64)
        dist = ((x-y[i,k])**2).sum(1)
        num = sum(np.clip(x+d,0,255)==y[i,k] for d in range(-n,n+1)).prod(1)
        for idx, score in zip((sse,feasible,like),(-dist,(num>0).astype(int),num)):
            if not num.any():
                score = -dist
            ties = np.flatnonzero(score==score.max())
            assert idx[i,k]==ties[(len(ties)-1)//2]
    return sse,feasible,like,miss


def controls():
    y = np.arange(256)[:,None]
    b = np.arange(256)[None,:]
    for n in (0,1,3):
        exact = sum(np.clip(b+d,0,255)==y for d in range(-n,n+1))
        np.testing.assert_array_equal(counts(y,b,n),exact)
    q = np.array([[[0,10,10],[254,85,107]]])
    bank = np.array([[[1,10,10],[0,11,11]]])
    s,f,l,m = rank(q,bank,1)
    assert (s[0,0],f[0,0],l[0,0])==(0,0,1) and m.tolist()==[[False,True]]
    assert s[0,1]==f[0,1]==l[0,1]
    for a,b in zip(sim.base.weather(),sim.base.weather(41901)):
        np.testing.assert_array_equal(a,b)


def run():
    controls()
    z,pre,(a,b,c) = sim.base.weather(537221)
    start = z[:,:1]
    N = len(z)
    assert N==96
    def sites(grid):
        return np.broadcast_to(grid,(N,len(grid)))
    draws = np.random.default_rng(537240).integers(N,size=(5000,N))
    print('96 training storms, 1536 sites per row. Thickness MAE in mm.')
    print('wind grid noise fallback changed-SSE changed-feasible SSE feasible likelihood L-SSE lo hi L-feasible')
    for wind in (1,0):
        blocks = pre.copy()
        blocks[:,:,6] *= wind
        def future(site):
            state,_ = sim.prefix(start,blocks,site)
            return np.stack([sim.base.mm(sim.step(sim.step(sim.step(state,x,site),y,site),c,site))
                             for x,y in ((a,b),(b,a))],-1)
        truth = sites(sim.SITES)
        target = future(truth)
        _,raw = sim.prefix(start,blocks,truth)
        for grid in sim.GRIDS:
            assert not np.isin(sim.SITES,grid).any()
            _,bank = sim.prefix(start,blocks,sites(grid))
            for n in (0,1,3):
                noise = np.random.default_rng(537230+n).integers(-n,n+1,raw.shape)
                query = np.clip(raw.astype(int)+noise,0,255)
                s,f,l,m = rank(query,bank,n)
                if not wind or not n:
                    assert np.array_equal(s,l) and np.array_equal(f,l)
                if not wind:
                    assert not m.any() and np.all(l==(len(grid)-1)//2)
                errors = [abs(future(grid[idx])-target).mean((1,2)) for idx in (s,f,l)]
                diff = errors[2]-errors[0]
                lo,hi = np.quantile(diff[draws].mean(1),[.025,.975])
                values = [e.mean() for e in errors]+[diff.mean(),lo,hi,(errors[2]-errors[1]).mean()]
                print(wind,len(grid),n,m.sum(),(l!=s).sum(),(l!=f).sum(),
                      *(f'{v:.8f}' for v in values))
    print('PASS byte counts, toy reversal, ties, fallback, seed, fixed-site audits, clean and calm controls')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
