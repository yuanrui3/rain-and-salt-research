"""Controlled no-deposition counterfactual with an explicit minimum-depth taper."""
from patch_reset import np,event,rates

DEPTH = np.linspace(.98,1.02,65)
QUERY = (DEPTH[:-1]+DEPTH[1:])/2
WIDTHS = (.001,.005,.02)


def smooth(x):
    t = np.clip(x,0,1)
    return t*t*(3-2*t)


def nearest(x):
    return np.floor(x+.5).astype(int)


def profile(q):
    k = rates(np.array([event(x,1) for x in q]))[-1]
    return 216.75*np.exp(-k-.23)


def peak(x):
    i,j = np.unravel_index(np.argmax(x),x.shape)
    return x[i,j],i,j


def simulation(width,n):
    x = DEPTH[:,None]
    v = QUERY[None,:]
    amplitude = profile(QUERY)[None,:]
    hard = amplitude*(x>v)
    intended = amplitude*smooth((x-v)/width)
    smallest = np.ones_like(hard)
    product = np.ones_like(hard)
    for j in range(n):
        for depth in (x-v*((j+1)/n),x-v+2*(j/n)):
            smallest = np.minimum(smallest,depth)
            product *= smooth(depth/width)
    # A signed linear depth after melting is only used to obtain a zero factor.
    for label,estimate in [('hard',hard),('minimum',amplitude*smooth(smallest/width)),
                           ('product',amplitude*product)]:
        raw,i,j = peak(abs(estimate-intended))
        delta = abs(nearest(estimate)-nearest(intended))
        yield label,np.count_nonzero(delta),*peak(delta),f'{raw:.10f}',i,j


def quantization(width):
    amp = profile(QUERY)
    safe = int(np.ceil(np.log2(1+.02*1.5*profile([.98])[0]/width)))
    errors = np.zeros(16,int)
    margin = 1.
    for bits in range(1,17):
        d = (1<<bits)-1
        centres = np.linspace(.98,1.02,d+1)
        middle = (centres[:-1]+centres[1:])/2
        for v,a in zip(QUERY,amp):
            # Outside the ramp, adjacent samples agree. Retain both neighbours.
            l = max(0,np.searchsorted(centres,v)-1)
            h = min(d,np.searchsorted(centres,v+width))
            x = np.r_[centres[l:h+1],middle[l:h]]
            y = a*smooth((x-v)/width)
            margin = min(margin,abs(y+.5-np.round(y+.5)).min())
            z = nearest(y)
            ref,cut = z[:h-l+1],z[h-l+1:]
            errors[bits-1] = max(errors[bits-1],max((cut-ref[:-1]).max(),(ref[1:]-cut).max()))
    assert margin>1e-9
    return safe,int(np.flatnonzero(errors<=1)[0]+1),*errors


if __name__=='__main__':
    for w in WIDTHS:
        for n in (1,2,10,60):
            for row in simulation(w,n):
                print(w,n,*row)
        print('bits',w,*quantization(w))
