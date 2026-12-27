"""Maximum useful displacement with two shared budgets and per-site caps."""
import numpy as np


def allocate(cap,budget,gain):
    assert cap.shape==(2,len(gain)) and budget.shape==(2,)
    assert all(np.isfinite(x).all() and x.min()>=0 for x in (cap,budget,gain))
    limits=np.minimum(cap,gain)
    effective=np.minimum(gain,limits.sum(0))
    exclusive=effective-limits[::-1]
    shared=limits.sum(0)-effective
    def fill(values,total):
        offset=np.r_[0.,np.cumsum(values)[:-1]]
        return np.minimum(values,np.maximum(0.,total-offset))
    flow=np.array([fill(v,t) for v,t in zip(exclusive,budget,strict=True)])
    for i in range(2):
        more=fill(shared,budget[i]-flow[i].sum())
        flow[i]+=more
        shared-=more
    cuts=[budget.sum(),budget[0]+limits[1].sum(),budget[1]+limits[0].sum(),effective.sum()]
    assert (flow>=-1e-12).all() and (flow<=cap+1e-12).all()
    assert (flow.sum(0)<=gain+1e-12).all() and (flow.sum(1)<=budget+1e-12).all()
    assert abs(flow.sum()-min(cuts))<1e-11
    return flow,min(cuts)
