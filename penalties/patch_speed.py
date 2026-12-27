"""Controlled cold events with bounded freezing rate."""
from math import ceil
from patch_envelope import fixture,load_model,study,MAX,bounds,encode,decode,endpoint_indices,sensitivity,rates,np
from patch_return import states


def weather(e,v):
    x = e.copy()
    x[:,3] = -6
    low = rates(x)[0]
    x[:,3] = -5
    x[:,3] = -6+(-v-low)/(rates(x)[0]-low)
    assert np.all(x[:,3]<-3)
    flux,_,target,k = rates(x)
    for a,b in ((flux,-v),(target,.85),(k,.23)):
        np.testing.assert_allclose(a,b,rtol=0,atol=1e-12)
    return x


def sample(q,e,bits,original,v):
    h,r = q
    f = int(study.SURFACE.packed(q)[2])
    a,b = bounds(h,f)
    ids = endpoint_indices(a,b,a,b,bits)
    vals = np.array([r]) if original else ids/MAX
    rep = decode(encode(vals,bits,a,b),bits,a,b)
    factor = sensitivity(-h,v,.23,184/60) if h<0 else 0.
    bound = ceil(factor*max(abs(vals-rep/MAX)))
    levels = np.r_[vals,rep/MAX]
    init = np.column_stack((np.full(len(levels),h),levels))
    z = states(init,np.tile(e,(len(levels),1)),0)
    y = study.SURFACE.packed(z)[:,:,2].astype(int)
    before,after = np.hsplit(y,2)
    diff = abs(before-after)
    minute,i = np.unravel_index(diff.argmax(),diff.shape)
    gap = int(diff.max())
    assert gap<=bound
    record = (minute+1,'original' if original else int(ids[i]),int(rep[i]),before[minute,i],
              after[minute,i],f'{e[3]:.10f}')
    if gap>1:
        pair = init[[i,len(vals)+i]]
        point = z[minute,[i,len(vals)+i]]
        d = np.clip(-point[:,0]/1.6,0,1)
        raw = 216.75*point[:,1]*d*d*(3-2*d)
        margin = min(abs(raw%1-.5))
        assert margin>0
        other = states(pair,np.tile(e,(2,1)),10)[minute]
        codes = study.SURFACE.packed(other)[:,2].astype(int)
        record += (f'{margin:.10f}',abs(codes[0]-codes[1]))
    return gap,bound,record


def main():
    z,_,events = fixture(load_model())
    for v in (1.,1.5,2.):
        cold = weather(events['cold'],v)
        print('speed',v,f'{cold[:,3].min():.10f}',f'{cold[:,3].max():.10f}',flush=True)
        for bits in (5,6):
            for original in (False,True):
                rows = [sample(q,e,bits,original,v) for q,e in zip(z,cold)]
                i = max(range(len(rows)),key=lambda j:rows[j][0])
                print(bits,int(original),rows[i][0],sum(r[0]>1 for r in rows),
                      max(r[1] for r in rows),i,*rows[i][2],flush=True)


if __name__=='__main__':
    main()
