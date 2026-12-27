"""A simultaneous readout bound when only one of two columns is frozen."""
import numpy as np
from patch_codec import dictionary,N
from patch_range import fixture,load_model,rates


def assignments():
    starts,reps = dictionary()
    return np.repeat(reps,np.diff(starts+[N]))


def report(e,step,decoded):
    v = rates(e)[0]
    initial = np.arange(N)
    gap = abs(decoded-initial)
    if (v<0).all():
        return [gap.max(),0,0,0,0,-1,-1,0.,0.]
    assert (v>0).all()
    time = (1600+initial[:,None])*3.6/v
    if step:
        time = step*np.ceil(time/step)
    low = np.minimum(time,time[decoded])
    high = np.maximum(time,time[decoded])
    active = (low<high)&(low<=11040)
    ticks = np.maximum(0,np.minimum(11041,np.ceil(high))-np.ceil(low)).astype(int)
    assert not ((ticks>0)&~active).any()
    bound = gap[active.any(axis=1)].max()
    i,j = np.argwhere(active&(gap[:,None]==bound))[0]
    def s(u):
        t = min(1.,u)
        return t*t*(3-2*t)
    return [gap.max(),active.sum(),(ticks>0).sum(),ticks.sum(),bound,i,j,
            255*s(bound/1250),216.75*s(bound/1600)]


if __name__=='__main__':
    decoded = assignments()
    for name,e in fixture(load_model())[2].items():
        for step in (0,10):
            head = report(e,step,decoded)
            print(name,step,*head[:-2],*(f'{x:.12f}' for x in head[-2:]))
