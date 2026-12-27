"""A shifted observation clock with the frozen minute dictionary."""
from patch_codec import dictionary,N,np
from patch_range import groups,fixture,load_model,cover,rates


def intervals(e,step,decoded):
    v = rates(e)[0]
    if (v<0).all():
        t = np.full((N,len(v)),11041)
    else:
        assert (v>0).all()
        raw = (1600+np.arange(N))[:,None]*3.6/v
        stride = step or 1
        assert abs(raw/stride-np.rint(raw/stride)).min()>1e-10
        t = np.minimum(11041,np.ceil(raw/stride).astype(int)*stride)
    low = np.minimum(t,t[decoded])
    high = np.maximum(t,t[decoded])
    right = np.full(N,N-1,int)
    cuts = np.flatnonzero((t[1:]!=t[:-1]).any(axis=1))
    right[cuts] = cuts
    right = np.minimum.accumulate(right[::-1])[::-1]
    active = high>low
    first = (-1,-1,-1)
    if active.any():
        sec = low[active].min()
        first = (sec,*np.argwhere(active&(low==sec))[0])
    counts = []
    union = np.zeros_like(active)
    for k in range(60):
        mismatch = low+(k-low)%60<high
        counts.append([mismatch.any(axis=1).sum(),mismatch.sum()])
        union |= mismatch
    assert counts[0]==[0,0]
    np.testing.assert_array_equal(active,union)
    return np.array(counts),[union.any(axis=1).sum(),union.sum(),*first],right


def main():
    model = load_model()
    events = fixture(model)[2]
    starts,reps = dictionary()
    decoded = np.repeat(reps,np.diff(starts+[N]))
    shading = list(groups(model))[-1][-1][1]
    combined = np.full(N,N-1,int)
    for step in (0,10):
        for name,e in events.items():
            counts,union,right = intervals(e,step,decoded)
            combined = np.minimum(combined,right)
            print('summary',step,name,*union,*cover(right)[:2],*cover(np.minimum(right,shading))[:2])
            for values in counts.T:
                print('stats',values[0],values.argmax(),f'{values.mean():.9f}',values.max())
            for k,row in enumerate(counts):
                print(k,*row)
    print('joint',*cover(combined)[:2],*cover(np.minimum(combined,shading))[:2])


if __name__=='__main__':
    main()
