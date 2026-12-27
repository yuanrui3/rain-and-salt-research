"""Collapse a strict liquid interval by summing implicit half-hour updates."""
import numpy as np
import lane_work as lanes

fs = lanes.fp.fs


def liquid(h,seconds,a,b):
    n,tail = np.divmod(seconds,1800)
    log_factor = -n*np.log1p(b/2)
    full = h*np.exp(log_factor)-a*np.expm1(log_factor)/b
    return (full+a*(tail/3600))/(1+b*(tail/3600))


def advance(z,event):
    a,b,goal,rate = fs.rates(event)
    h,seconds = z[:,0],event[:,2]
    end = h+a*(seconds/3600)
    frozen = (seconds>1800)&(h<0)&(end<0)
    trial = (seconds>1800)&(h>0)&(b>0)
    forecast = np.zeros_like(h)
    forecast[trial] = liquid(h[trial],seconds[trial],a[trial],b[trial])
    wet = trial&(forecast>0)
    out = z.copy()
    slow = ~(wet|frozen)
    if slow.any():
        out[slow] = fs.rollout.advance(z[slow],event[slow],1800)
    out[wet,0] = forecast[wet]
    out[wet,1] = 0.
    n,tail = np.divmod(seconds[frozen],1800)
    factor = np.maximum(0,1-rate[frozen]/2)**n
    factor *= np.maximum(0,1-rate[frozen]*(tail/3600))
    out[frozen,0] = end[frozen]
    out[frozen,1] = goal[frozen]+(z[frozen,1]-goal[frozen])*factor
    return out,frozen,wet,trial&(end>0)


def report(check=None):
    z,e,_ = fs.study.select(*fs.rollout.generate('train'))
    logs,_ = fs.simulate(z,e,'uniform')
    target = z.copy()
    for event in e[:,:4].transpose(1,0,2):
        target = fs.rollout.advance(target,event,10)
    gate = fs.surface.smooth((fs.surface.packed(target)[:,0]/255.-.04)/.9)
    counts = np.zeros(4,int)
    work = np.zeros((3,4),int)
    diff = np.zeros((2,2),int)
    worst = np.zeros(2)
    changed = 0
    for t in range(2):
        first,last = e[:,3].copy(),e[:,3].copy()
        first[:,2] = 480
        last[:,2] -= 480
        state = z.copy()
        for j,event in enumerate([*e[:,:3].transpose(1,0,2),*((last,first) if t else (first,last))]):
            before = state
            state,frozen,wet,linear = advance(before,event)
            ref = logs[t][j][0]
            worst = np.maximum(worst,np.max(abs(ref-state),axis=0))
            diff[int(j==4)] += (fs.surface.packed(ref)!=fs.surface.packed(state))[:,[0,2]].sum(axis=0)
            counts += [frozen.sum(),wet.sum(),linear.sum(),(linear&~wet).sum()]
            n = np.ceil(event[:,2]/1800).astype(int)
            for policy,steps in enumerate((n,np.where(frozen,1,n),np.where(frozen|wet,1,n))):
                for side in (0,1):
                    cost = steps[side::2]
                    work[policy] += [cost.sum(),164*cost.max(),lanes.price(cost,32,None),lanes.price(cost,32,cost)]
            if check:
                check(before,event,state,frozen,wet,linear,t,j)
        a,b = fs.render(ref,gate),fs.render(state,gate)
        bad = np.concatenate([abs(a[k]-b[k]) for k in ('normal','rough')],axis=2)
        changed += (~(bad<=1e-12)).any(axis=(1,2)).sum()
    print('collapsed',*counts)
    for name,row in zip(('uniform','frozen','both'),work,strict=True):
        print(name,*row)
    print('state',*worst)
    print('bytes',*diff.ravel(),'material',changed)
    assert max(worst)<=1e-10 and not diff.any() and changed==0
    return counts,work


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
