"""Compare sorted partitions at integer observation times."""
from pathlib import Path
import numpy as np
from patch_codec import dictionary,N
from patch_range import fixture,load_model
from test_patch_range import direct,reverse
from test_patch_timing import crossing
from cell import advance


def oracle(e,step,decoded):
    indices = np.arange(N)
    depths = (1600+indices)/1000
    left = np.zeros(N,int)
    times = np.arange(11041)
    samples = times-times%step if step else times
    counts = np.zeros((60,2),int)
    speed = np.array([1/crossing((-1.,0.),q) for q in e])
    cuts = np.searchsorted(depths,samples[:,None]*speed,side='right')
    left[cuts[(cuts>0)&(cuts<N)]] = cuts[(cuts>0)&(cuts<N)]
    left = np.maximum.accumulate(left)
    union = np.zeros((N,len(e)),bool)
    for offset in range(60):
        for j,thresholds in enumerate(cuts[offset::60].T):
            classes = np.searchsorted(thresholds,indices,side='right')
            m = classes!=classes[decoded]
            union[:,j] |= m
            if not j:
                flags = m.copy()
            else:
                flags |= m
            counts[offset,1] += m.sum()
        counts[offset,0] = flags.sum()
    earliest = None
    for t,row in enumerate(cuts):
        relevant = np.flatnonzero((row>0)&(row<N))
        for j in relevant:
            c = row[j]
            if decoded[c-1]<c<=decoded[c]:
                continue
            idx = min(c,np.searchsorted(decoded,c))
            record = (t,idx,j)
            earliest = record if earliest is None else min(earliest,record)
        if earliest is not None:
            break
    return left,counts,union,earliest


def verify_first(e,step,decoded,witness):
    t,i,j = witness
    initial = np.column_stack((-(1600+np.array([i,decoded[i]]))/1000,np.zeros(2)))
    for s in (t-1,t):
        forcing = np.tile(e[j],(2,1))
        forcing[:,2] = s-s%step if step else s
        flags = advance(initial,forcing,step)[:,0]<0
        assert (flags[0]!=flags[1])==(s==t)


def check():
    rows = iter(Path(__file__).with_name('patch-offset.txt').read_text().splitlines())
    starts,reps = dictionary()
    grid = np.arange(N)
    decoded = np.array(reps)[np.searchsorted(starts,grid,side='right')-1]
    events = fixture(load_model())[2]
    shading = np.zeros(N,int)
    for step in (0,10):
        for name,e in events.items():
            for r in (0.,.5,1.):
                bounds = direct(e,step,r)
                shading = np.maximum(shading,bounds[1])
                if name=='cold':
                    assert not bounds.any()
    def covers(x):
        result = []
        for lo in (x,np.maximum(x,shading)):
            hi = np.searchsorted(lo,grid,side='right')-1
            result.extend(reverse(lo,hi)[:2])
        return result
    combined = np.zeros(N,int)
    for step in (0,10):
        for name in ('thaw','cold'):
            if name=='thaw':
                left,counts,union,first = oracle(events[name],step,decoded)
                verify_first(events[name],step,decoded,first)
            else:
                left = np.zeros(N,int)
                counts = np.zeros((60,2),int)
                union = np.zeros((N,26),bool)
                first = (-1,-1,-1)
            combined = np.maximum(combined,left)
            row = next(rows).split()
            assert row[:3]==['summary',str(step),name]
            assert list(map(int,row[3:]))==[union.any(axis=1).sum(),union.sum(),*first,*covers(left)]
            assert not counts[0].any()
            for x in counts.T:
                row = next(rows).split()
                assert row[0]=='stats'
                np.testing.assert_allclose(list(map(float,row[1:])),
                    [0,list(x).index(max(x)),sum(x)/60,max(x)],atol=1e-9,rtol=0)
            for k,pair in enumerate(counts):
                assert list(map(int,next(rows).split()))==[k,*pair]
    assert next(rows).split()==['joint',*map(str,covers(combined))]
    assert not list(rows)


if __name__=='__main__':
    check()
