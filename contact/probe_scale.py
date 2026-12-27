"""Equal code budgets with bounded perturbation before rounding."""
import numpy as np
from probe_joint import attributes,regions,PAIRS

BUDGETS = ((24,),(8,8,8),(12,6,6),(16,4,4),(20,2,2))
ERRORS = (0,1,2,4,8)


def grid(a):
    ratios = [float(v).as_integer_ratio() for v in a.flat]
    base = max(q for _,q in ratios)
    assert all(base%q==0 for _,q in ratios)
    return 1020*base,np.array([1020*p*(base//q) for p,q in ratios],dtype=object).reshape(a.shape)


def bounds(data,e):
    den,x = data
    shift = (den//1020)*e
    return den,np.stack((np.maximum(x-shift,0),np.minimum(x+shift,den)))


def quantized(pair,widths):
    den,edges = pair
    scales = np.array([(1<<b)-1 for b in widths],dtype=object)
    return ((2*edges[...,:len(widths)]*scales+den)//(2*den)).astype(np.int64)


def ordered(pair):
    values = pair[1]
    order = {x:i for i,x in enumerate(sorted(set(values.flat)))}
    return np.array([order[x] for x in values.flat]).reshape(values.shape)


def collisions(edges):
    lo,hi = edges
    # The same pair of candidate sites must work for every stored channel.
    result = np.zeros((443,len(PAIRS)),dtype=bool)
    groups = regions()['near']
    ids = np.array([list(g)+[g[0]]*(5-len(g)) for g in groups])
    for k,(i,j) in enumerate(PAIRS):
        mask = (lo[:,None,i,0]<=hi[None,:,j,0])&(lo[None,:,j,0]<=hi[:,None,i,0])
        if lo.shape[-1]>1:
            a,b = np.nonzero(mask)
            mask[a,b] = ((lo[a,i,1:]<=hi[b,j,1:])&(lo[b,j,1:]<=hi[a,i,1:])).all(axis=1)
        result[:221,k] = mask.diagonal()
        result[221:442,k] = mask[ids[:,:,None],ids[:,None,:]].any(axis=(1,2))
        result[442,k] = mask.any()
    return result


def main():
    print('mode e_1020 bits path_changes known_pass pairs near_pass pairs global_pass pairs')
    for mode in ('neural','reference','base'):
        a,b = map(grid,attributes(mode))
        last = {}
        for e in ERRORS:
            x,y = bounds(a,e),bounds(b,e)
            raw = ordered(x)
            ref = {}
            for widths in ((0,),(0,0,0),*BUDGETS):
                tag = '/'.join(map(str,widths))
                if widths[0]==0:
                    changes = '-'
                    out = collisions(raw[...,:len(widths)])
                    ref[len(widths)] = out
                else:
                    codes = quantized(x,widths)
                    changes = np.count_nonzero(codes!=quantized(y,widths))
                    out = collisions(codes)
                    assert not (ref[len(widths)]&~out).any()
                if widths in last:
                    assert not (last[widths]&~out).any()
                last[widths] = out
                stats = [(int((~u.any(axis=1)).sum()),int(u.sum())) for u in np.split(out,[221,442])]
                print(mode,e,tag,changes,*(v for item in stats for v in item),flush=True)


if __name__=='__main__':
    main()
