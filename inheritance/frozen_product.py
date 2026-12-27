"""Collapse only strictly frozen intervals under constant forcing."""
import numpy as np
import frozen_skip as fs


def advance(z,event):
    a,_,goal,rate = fs.rates(event)
    seconds = event[:,2]
    end = z[:,0]+a*(seconds/3600)
    use = (seconds>1800)&(z[:,0]<0)&(end<0)
    out = z.copy()
    if (~use).any():
        out[~use] = fs.rollout.advance(z[~use],event[~use],1800)
    n,tail = np.divmod(seconds[use],1800)
    factors = np.maximum(0,1-rate[use]/2)**n
    factors *= np.maximum(0,1-rate[use]*(tail/3600))
    out[use,0] = end[use]
    out[use,1] = goal[use]+(z[use,1]-goal[use])*factors
    return out,use


def run(check=None):
    z,e,_ = fs.study.select(*fs.rollout.generate('train'))
    logs,_ = fs.simulate(z,e,'uniform')
    target = z.copy()
    for event in e[:,:4].transpose(1,0,2):
        target = fs.rollout.advance(target,event,10)
    gate = fs.surface.smooth((fs.surface.packed(target)[:,0]/255.-.04)/.9)
    counts = np.zeros((2,2),int)
    changed = active = padded = collapsed = 0
    worst = np.zeros(2)
    for t in range(2):
        a,b = e[:,3].copy(),e[:,3].copy()
        a[:,2] = 480
        b[:,2] -= 480
        state = z.copy()
        for j,event in enumerate([*e[:,:3].transpose(1,0,2),*((b,a) if t else (a,b))]):
            prev = state
            state,use = advance(prev,event)
            work = np.where(use,1,np.ceil(event[:,2]/1800)).astype(int)
            active += int(work.sum())
            padded += 164*sum(int(work[o::2].max()) for o in (0,1))
            collapsed += int(use.sum())
            ref = logs[t][j][0]
            delta = abs(ref-state)
            bad = ~(delta<=1e-10)
            if bad.any():
                print('state mismatch',t,j,np.argwhere(bad).tolist())
            worst = np.maximum(worst,np.max(delta,axis=0))
            diff = (fs.surface.packed(ref)!=fs.surface.packed(state))[:,[0,2]]
            counts[int(j==4)] += diff.sum(axis=0)
            if diff.any():
                print('byte mismatch',t,j,np.argwhere(diff).tolist())
            if check:
                check(prev,event,state,use,work)
        left,right = fs.render(ref,gate),fs.render(state,gate)
        differences = np.concatenate([abs(left[k]-right[k]) for k in ('normal','rough')],axis=2)
        bad = ~(differences<=1e-12)
        if bad.any():
            print('material mismatch',t,np.argwhere(bad).tolist())
        changed += int(bad.any(axis=(1,2)).sum())
    print('work',collapsed,active,padded)
    print('state',*worst)
    print('codes',*counts.ravel(),'material',changed)
    assert max(worst)<=1e-10 and not counts.any() and changed==0


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
