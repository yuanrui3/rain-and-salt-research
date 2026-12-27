"""Active and padded step totals for global refinement policies."""
import event_repair as er
import numpy as np

BUDGETS = (2,5,10,25)
EPS = 1e-9


def work(events,mask):
    # Both orders have the same set of event lengths. Both schedules have
    # the same two lengths for the final interval, in opposite order.
    lengths = events[::2,:4,2].astype(int)
    assert np.array_equal(lengths,events[::2,:4,2])
    lengths[:,3] -= 480
    steps = np.column_stack((lengths,np.full(164,480)))
    limits = np.array([10 if mask&bit else 3600 for bit in (1,2,4,8,8)])
    counts = (steps+limits-1)//limits
    return int(counts.sum()*4),int(counts.max(axis=0).sum()*4*164)


def choices(cost,loss):
    front = []
    for i in range(16):
        dominated = any(cost[j]<=cost[i] and loss[j]<=loss[i]+EPS and
                        (cost[j]<cost[i] or loss[j]<loss[i]-EPS) for j in range(16))
        if not dominated:
            front.append(i)
    picks = []
    for b in BUDGETS:
        valid = [i for i in range(16) if cost[i]<=b*cost[0]]
        best = min(loss[i] for i in valid)
        picks.append(min((cost[i],i) for i in valid if loss[i]<=best+EPS)[1])
    return front,picks


def name(i):
    return ''.join(c for j,c in enumerate('PWDS') if i&(1<<j)) or 'None'


def run(check=None):
    z,e,_ = er.study.select(*er.rollout.generate('train'))
    ref,paths = er.paths(z,e,10,3600)
    def contrast(y):
        ice = np.maximum(0,-y[...,0])
        return ice[...,::2]-ice[...,1::2]
    loss = [float(np.mean(abs(contrast(paths[m])-contrast(ref)))) for m in range(16)]
    costs = [work(e,m) for m in range(16)]
    for i,(a,p) in enumerate(costs):
        print(name(i),a,p,f'{1000*loss[i]:.6f}')
    for k,col in enumerate(zip(*costs)):
        front,picks = choices(col,loss)
        print(k,'front',*map(name,front))
        print(k,'budgets',*map(name,picks))
        if check:
            check(e,k,col,loss,front,picks)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
